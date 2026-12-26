# ShotLedgerKit

[简体中文](README.zh-CN.md) · **0.1.0-rc.1** · Private preview · [License decision pending](LICENSING.md)

**Which shots need another review after a handoff?** An editor receives a folder.
The caption file still has the same name. Its bytes changed. ShotLedgerKit compares
the folder with a trusted receipt and points to the shot that uses that caption.

One Python file. No package install, media decoder, account or network access.
For small production teams handing off scripts, boards, generated takes, sound or captions.

## Try the two-shot example

Use Python 3.10+ on macOS or Linux. From the repository root, in a fresh checkout, run

```sh
python3 shotledgerkit.py check examples/lantern/project.json
python3 shotledgerkit.py snapshot examples/lantern/project.json --out review
python3 shotledgerkit.py verify examples/lantern/project.json review/receipt.json
```

Expect `"ok": true`, 3 assets and 2 shots. The new `review` directory contains
`receipt.json` (the complete manifest and SHA-256 digests) and `report.md`
(a shot list and file references readable in Obsidian). No media is copied.
Choose a new directory for each snapshot. Keep the original receipt in a trusted place.

**Simulate a replacement.** In a POSIX shell, edit only a temporary copy.

```sh
demo=$(mktemp -d) && cp -R examples/lantern "$demo/project" &&
printf '\nRevision\n' >> "$demo/project/assets/end card.srt" &&
python3 shotledgerkit.py verify "$demo/project/project.json" review/receipt.json
```

Expected exit code `1`. Only S020 needs review.

```json
{"asset_issues": {"caption": ["content_changed"]}, "assets": 3, "ok": false, "review_shots": ["S020"], "shot_edits": [], "shots": 2}
```

A change to the shared script affects both shots. A different asset reference
in just one shot also triggers review, even when all files are byte-identical.

## Use your own project

1. Copy [project.json](examples/lantern/project.json) into the folder that contains your assets. Edit the IDs, paths, source labels and version pins. For example, `copy@3` must refer to asset `copy` with version `"3"`. Use an opaque source label such as `camera-A` or `gen-run-07`.
2. Run `check`, fix errors, review the actual creative work, then take a `snapshot`. Transfer the manifest and listed assets separately through your approved channel, preserving relative paths.
3. On receipt run `verify` against an independently trusted copy of the JSON receipt. Review the listed shots before accepting any new baseline. The Markdown report is for reading. Edits to it do not affect verification.

| Exit | Meaning | Next action |
| --- | --- | --- |
| 0 | Checked, snapshot created, or match | Check the command you ran. Only verify compares to a baseline. |
| 1 | File problem or difference | Inspect `asset_issues`, `shot_edits` and `review_shots`. |
| 2 | Invalid input, CLI usage or I/O failure | Fix the input or destination. Never use a partial output. |

[Format and diagnostics](FORMAT.md) · [Privacy and limitations](SECURITY.md) · [Tests and contributing](CONTRIBUTING.md) · [Maintenance plan](ROADMAP.md)

Only declared files are read. No timeline order, codec, license, authenticity or visual quality checks.
The example is synthetic. No external adoption is claimed.
