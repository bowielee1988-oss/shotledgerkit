import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

import shotledgerkit as kit

ROOT = Path(kit.__file__).resolve().parent
SAMPLE = ROOT / "examples" / "lantern"
PROJECT = json.loads((SAMPLE / "project.json").read_text(encoding="utf-8"))


class ContractTests(unittest.TestCase):
    def setUp(self):
        self.data = copy.deepcopy(PROJECT)

    def reject(self, message):
        with self.assertRaisesRegex(kit.Invalid, message):
            kit.validate(self.data)

    def test_non_integer_formats(self):
        for invalid in (True, 1.0, "1", None, 2):
            self.data["format"] = invalid
            self.reject("format")

    def test_unknown_fields(self):
        self.data["assets"][0]["notes"] = "no free text"
        self.reject("fields")

    def test_missing_source(self):
        del self.data["assets"][0]["source"]
        self.reject("fields")

    def test_invalid_identifiers(self):
        for value in ("", "a@b", "two words", "x\n", [], 7):
            self.data["shots"][0]["id"] = value
            self.reject("shot ID")

    def test_duplicate_ids(self):
        for key in ("assets", "shots"):
            self.data[key].append(self.data[key][0])
            self.reject("duplicate")
            self.data[key].pop()

    def test_invalid_collections(self):
        for value in (None, {}, [], "ref", [None]):
            self.data["shots"] = value
            self.reject("expected|fields")

    def test_conflicting_references(self):
        for refs in ([], ["copy@3", "copy@3"], ["copy@2"], ["ghost@0"], ["copy"], [{}]):
            self.data["shots"][0]["uses"] = refs
            self.reject("reference|conflict|unknown")

    def test_portability(self):
        for path in ("/a", "../a", "a/../b", "./a", "a//b", "a/", "a\\b",
                     "C:/a", "a\x00b", "file:stream", "a. ", "nul.txt", "CON", "lpt1"):
            with self.subTest(path=path), self.assertRaises(kit.Invalid):
                kit.path_key(path)

    def test_canonical_and_case_collisions(self):
        self.data["assets"][0]["path"] = "Café.txt"
        self.data["assets"][1]["path"] = "cafe\u0301.TXT"
        self.reject("collision")

    def test_digest_many_blocks(self):
        with TemporaryDirectory() as d:
            root = Path(d).resolve()
            body = bytes(range(256)) * 8193
            (root / "clip.bin").write_bytes(body)
            self.assertEqual(kit.fingerprint(root, "clip.bin"), hashlib.sha256(body).hexdigest())


class CLITests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name)
        self.root = self.cwd / "剪辑 copy"
        shutil.copytree(SAMPLE, self.root)
        self.manifest = self.root / "project.json"
        self.assets = self.root / "assets"
        self.out = self.cwd / "review"
        self.receipt = self.out / "receipt.json"
        self.data = copy.deepcopy(PROJECT)

    def save(self):
        self.manifest.write_text(json.dumps(self.data), encoding="utf-8")

    def cli(self, command, *args, code=0):
        result = subprocess.run([sys.executable, "-I", ROOT / "shotledgerkit.py",
                                 command, self.manifest, *args], cwd=self.cwd,
                                capture_output=True, encoding="utf-8", timeout=10)
        self.assertEqual(result.returncode, code, (result.stdout, result.stderr))
        self.assertEqual(result.stderr, "")
        self.assertNotIn(str(self.cwd), result.stdout)
        return json.loads(result.stdout)

    def snapshot(self, code=0):
        return self.cli("snapshot", "--out", self.out, code=code)

    def verify(self, code=0):
        return self.cli("verify", self.receipt, code=code)

    def test_roundtrip_and_privacy(self):
        (self.root / "unlisted").write_text("extra", encoding="utf-8")
        self.assertEqual(self.cli("check")["shots"], 2)
        self.snapshot()
        self.assertTrue(self.verify()["ok"])
        self.assertEqual(sorted(p.name for p in self.out.iterdir()), ["receipt.json", "report.md"])
        for file in self.out.iterdir():
            body = file.read_text(encoding="utf-8")
            for key in ("纸灯.svg", "S020", "copy@3"):
                self.assertIn(key, body)
            for key in ("unlisted", str(self.cwd), "A light in the rain"):
                self.assertNotIn(key, body)

    def test_relocate_and_reproduce(self):
        self.snapshot()
        self.manifest = shutil.copytree(self.root, self.cwd / "receiver") / "project.json"
        self.verify()
        self.cli("snapshot", "--out", "again")
        for file in self.out.iterdir():
            self.assertEqual(file.read_bytes(), (self.cwd / "again" / file.name).read_bytes())

    def test_no_overwrite(self):
        self.snapshot()
        original = self.receipt.read_bytes()
        self.assertIn("exists", self.snapshot(2)["error"])
        self.assertEqual(self.receipt.read_bytes(), original)

    def test_missing_and_replaced_together(self):
        self.snapshot()
        (self.assets / "纸灯.svg").unlink()
        (self.assets / "end card.srt").write_bytes(b"updated")
        result = self.verify(1)
        self.assertEqual(result["asset_issues"], {"board": ["missing"], "caption": ["content_changed"]})
        self.assertEqual(result["review_shots"], ["S010", "S020"])

    def test_only_affected_shot(self):
        self.snapshot()
        (self.assets / "end card.srt").write_bytes(b"changed")
        self.assertEqual(self.verify(1)["review_shots"], ["S020"])

    def test_shared_script(self):
        self.snapshot()
        (self.assets / "script.md").write_bytes(b"new")
        self.assertEqual(self.verify(1)["review_shots"], ["S010", "S020"])

    def test_metadata_only(self):
        self.snapshot()
        self.data["assets"][1]["source"] = "revised"
        self.save()
        result = self.verify(1)
        self.assertEqual(result["asset_issues"], {"board": ["metadata_changed"]})
        self.assertEqual(result["review_shots"], ["S010"])

    def test_stale_version_before_snapshot(self):
        self.data["assets"][0]["version"] = "4"
        self.save()
        self.assertIn("version conflict", self.snapshot(2)["error"])
        self.assertFalse(self.out.exists())

    def test_shot_reassignment_without_byte_change(self):
        self.snapshot()
        self.data["shots"][0]["uses"] = ["copy@3", "caption@1"]
        self.save()
        result = self.verify(1)
        self.assertEqual(result["shot_edits"], ["S010"])
        self.assertEqual(result["asset_issues"], {})

    def test_added_and_removed(self):
        self.snapshot()
        self.data["shots"].pop()
        self.data["assets"].pop()
        self.data["assets"].append(dict(self.data["assets"][0], id="new", path="new.txt"))
        self.data["shots"].append({"id": "S030", "uses": ["new@3"]})
        (self.root / "new.txt").write_bytes(b"new")
        self.save()
        result = self.verify(1)
        self.assertEqual(result["review_shots"], ["S020", "S030"])
        self.assertEqual(result["asset_issues"], {"caption": ["removed"], "new": ["added"]})

    def test_order_ignored(self):
        self.snapshot()
        for key in ("assets", "shots"):
            self.data[key].reverse()
        self.data["shots"][0]["uses"].reverse()
        self.save()
        self.verify()

    def test_size_limit(self):
        self.manifest.write_bytes(b" " * (kit.MAX_JSON + 1))
        self.assertIn("8 MiB", self.cli("check", code=2)["error"])

    def test_verified_version_bump(self):
        self.snapshot()
        self.data["assets"][0]["version"] = "4"
        for shot in self.data["shots"]:
            shot["uses"][0] = "copy@4"
        self.save()
        result = self.verify(1)
        self.assertEqual(result["asset_issues"], {"copy": ["metadata_changed"]})
        self.assertEqual(result["shot_edits"], ["S010", "S020"])

    def test_unsafe_path_does_not_leak(self):
        self.data["assets"][0]["path"] = str(self.manifest)
        self.save()
        self.assertIn("unsafe", self.snapshot(2)["error"])
        self.assertFalse(self.out.exists())

    def test_invalid_json(self):
        for value in (b'{"a":1,"a":2}', b"\xff", b"[", b"[" * 2000):
            self.manifest.write_bytes(value)
            self.assertFalse(self.cli("check", code=2)["ok"])

    def test_bad_receipts(self):
        self.snapshot()
        receipt = json.loads(self.receipt.read_text(encoding="utf-8"))
        receipt["manifest"]["project"] = "other"
        self.receipt.write_text(json.dumps(receipt), encoding="utf-8")
        self.assertIn("another project", self.verify(2)["error"])
        receipt["sha256"]["copy"] = "not-a-digest"
        self.receipt.write_text(json.dumps(receipt), encoding="utf-8")
        self.assertIn("hashes", self.verify(2)["error"])

    def test_no_partial_receipt_for_missing_file(self):
        (self.assets / "script.md").unlink()
        self.snapshot(1)
        self.assertFalse(self.out.exists())

    def test_symlink_parent(self):
        other = self.assets.rename(self.cwd / "elsewhere")
        self.assets.symlink_to(other, target_is_directory=True)
        self.assertEqual(self.snapshot(1)["asset_issues"]["copy"], ["symlink"])
        self.assertFalse(self.out.exists())

    def test_symlink_leaf(self):
        leaf = self.assets / "script.md"
        leaf.unlink()
        leaf.symlink_to(self.manifest)
        self.assertEqual(self.cli("check", code=1)["asset_issues"]["copy"], ["symlink"])

    def test_directory_instead_of_media(self):
        self.data["assets"][0]["path"] = "assets"
        self.save()
        self.assertEqual(self.cli("check", code=1)["asset_issues"]["copy"], ["unsafe_file"])


if __name__ == "__main__":
    unittest.main()
