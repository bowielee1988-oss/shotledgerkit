"""Offline shot-level handoff receipts. Python 3.10+."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import unicodedata

VERSION = "0.1.0-rc.1"
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,63}")
MAX_JSON = 8 * 1024 * 1024


class Invalid(ValueError):
    """A contract error safe to print without echoing the offending input."""


def require(condition, message):
    if not condition:
        raise Invalid(message)


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, "duplicate JSON key")
        result[key] = value
    return result


def load(path):
    require(path.is_file() and not path.is_symlink(), "expected a regular JSON file")
    with path.open("rb") as handle:
        raw = handle.read(MAX_JSON + 1)
    require(len(raw) <= MAX_JSON, "JSON exceeds 8 MiB")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)
    except Invalid:
        raise
    except (ValueError, RecursionError) as exc:
        raise Invalid("invalid UTF-8 JSON") from exc


def fields(obj, keys, label):
    require(isinstance(obj, dict) and obj.keys() == set(keys.split()), f"invalid fields in {label}")


def token(value, label):
    require(isinstance(value, str) and TOKEN.fullmatch(value), f"invalid {label}")


def path_key(value):
    require(isinstance(value, str) and len(value) <= 1024, "invalid asset path")
    for part in value.split("/"):
        require(part and not part.endswith((" ", ".")) and part.isprintable()
                and not re.search(r'[\\:*?"<>|]', part), "unsafe asset path")
        device = part.split(".")[0].rstrip().upper()
        require(not re.fullmatch(r"CON|PRN|AUX|NUL|(?:COM|LPT)[1-9¹²³]", device),
                "reserved device name")
    return unicodedata.normalize("NFC", value).casefold()


def validate(data):
    fields(data, "format project assets shots", "project")
    require(type(data["format"]) is int and data["format"] == 1, "expected format 1")
    token(data["project"], "project ID")
    for key in ("assets", "shots"):
        require(isinstance(data[key], list) and data[key], f"expected nonempty {key} list")

    assets = {}
    paths = set()
    for index, asset in enumerate(data["assets"]):
        label = f"assets[{index}]"
        fields(asset, "id version path source role", label)
        for key in ("id", "version", "source", "role"):
            token(asset[key], f"{label}.{key}")
        aid = asset["id"]
        require(aid not in assets, f"duplicate asset ID {aid}")
        normalized = path_key(asset["path"])
        require(normalized not in paths, f"path collision at {aid}")
        paths.add(normalized)
        assets[aid] = asset

    seen = set()
    for index, shot in enumerate(data["shots"]):
        fields(shot, "id uses", f"shots[{index}]")
        sid, uses = shot["id"], shot["uses"]
        token(sid, "shot ID")
        require(sid not in seen, f"duplicate shot ID {sid}")
        seen.add(sid)
        require(isinstance(uses, list) and uses, f"expected references in {sid}")
        refs = set()
        for ref in uses:
            require(isinstance(ref, str) and ref.count("@") == 1, f"invalid reference in {sid}")
            aid, version = ref.split("@")
            token(aid, f"asset reference in {sid}")
            token(version, f"version in {sid}")
            require(aid in assets, f"unknown asset in {sid} ({aid})")
            current = assets[aid]["version"]
            require(current == version,
                    f"version conflict in {sid} for {aid} (pinned {version}, listed {current})")
            require(aid not in refs, f"duplicate reference in {sid} for {aid}")
            refs.add(aid)
    return assets


def fingerprint(root, relative):
    path = root
    for part in relative.split("/"):
        path = path / part
        if path.is_symlink():
            return "symlink"
    if not path.exists():
        return "missing"
    if not path.is_file() or not path.resolve().is_relative_to(root):
        return "unsafe_file"
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        before = os.fstat(handle.fileno())
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
        after = path.stat()
    if (before.st_dev, before.st_ino, before.st_size, before.st_mtime_ns) != (
            after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns):
        return "unstable"
    return digest.hexdigest()


def scan(root, assets):
    hashes, errors = {}, {}
    for aid, asset in assets.items():
        try:
            value = fingerprint(root, asset["path"])
        except OSError:
            value = "unreadable"
        if len(value) == 64:
            hashes[aid] = value
        else:
            errors[aid] = [value]
    return hashes, errors


def affected(data, changed):
    return {s["id"] for s in data["shots"]
            if any(ref.split("@")[0] in changed for ref in s["uses"])}


def compare(data, assets, hashes, errors, receipt):
    fields(receipt, "manifest sha256", "receipt")
    old, expected = receipt["manifest"], receipt["sha256"]
    previous = validate(old)
    require(isinstance(expected, dict) and expected.keys() == previous.keys()
            and all(isinstance(h, str) and re.fullmatch("[a-f0-9]{64}", h)
                    for h in expected.values()), "invalid receipt hashes")
    require(data["project"] == old["project"], "receipt belongs to another project")
    for aid in previous.keys() | assets.keys():
        if aid not in assets:
            errors[aid] = ["removed"]
        elif aid not in previous:
            errors.setdefault(aid, []).append("added")
        else:
            if assets[aid] != previous[aid]:
                errors.setdefault(aid, []).append("metadata_changed")
            if aid in hashes and hashes[aid] != expected[aid]:
                errors.setdefault(aid, []).append("content_changed")

    def shots(manifest):
        return {s["id"]: set(s["uses"]) for s in manifest["shots"]}

    left, right = shots(old), shots(data)
    edits = {sid for sid in left.keys() | right.keys() if left.get(sid) != right.get(sid)}
    return edits, affected(old, errors) | affected(data, errors) | edits


def report(data, hashes):
    lines = [f'# {data["project"]} — shot handoff', '', '## Shots', '']
    for shot in data["shots"]:
        lines.append(f'- **{shot["id"]}** → ' + ', '.join(f'`{r}`' for r in shot["uses"]))
    lines.extend(['', '## Asset fingerprints', ''])
    for asset in data["assets"]:
        aid = asset["id"]
        lines.extend([f'### {aid} @ {asset["version"]}', '',
                      f'Role `{asset["role"]}` · Source `{asset["source"]}`', '',
                      '    ' + asset["path"], '    sha256 ' + hashes[aid], ''])
    return '\n'.join(lines)


def write_bundle(out, data, hashes):
    receipt = json.dumps({"manifest": data, "sha256": hashes}, ensure_ascii=False,
                         indent=2, sort_keys=True) + "\n"
    require(len(receipt.encode()) <= MAX_JSON, "receipt too large")
    try:
        out.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise Invalid("output already exists, choose a new directory") from exc
    for name, body in [("report.md", report(data, hashes)), ("receipt.json", receipt)]:
        with (out / name).open("x", encoding="utf-8", newline="\n") as handle:
            handle.write(body)


def run(args):
    data = load(args.manifest)
    assets = validate(data)
    hashes, errors = scan(args.manifest.parent.resolve(), assets)
    edits = set()
    review = affected(data, errors)
    if args.command == "verify":
        edits, review = compare(data, assets, hashes, errors, load(args.receipt))
    elif args.command == "snapshot" and not errors:
        write_bundle(args.out, data, hashes)
    return {"ok": not (errors or edits), "assets": len(assets), "shots": len(data["shots"]),
            "asset_issues": errors, "shot_edits": sorted(edits), "review_shots": sorted(review)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=VERSION)
    commands = parser.add_subparsers(dest="command", required=True)
    for name, help_text in [("check", "check references and read files"),
                            ("snapshot", "create a new receipt and Markdown report"),
                            ("verify", "compare against a trusted receipt")]:
        command = commands.add_parser(name, help=help_text)
        command.add_argument("manifest", type=Path)
        if name == "snapshot":
            command.add_argument("--out", required=True, type=Path)
        if name == "verify":
            command.add_argument("receipt", type=Path)
    args = parser.parse_args()
    try:
        result = run(args)
    except Invalid as exc:
        result = {"ok": False, "error": str(exc)}
    except OSError:
        result = {"ok": False, "error": "I/O failure, check input and output permissions"}
    print(json.dumps(result, sort_keys=True))
    return 2 if "error" in result else int(not result["ok"])


if __name__ == "__main__":
    sys.exit(main())
