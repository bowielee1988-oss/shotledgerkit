# Format 1

[Complete fixture](examples/lantern/project.json) · UTF-8 JSON, up to 8 MiB per manifest or receipt. No duplicate keys or extra fields.

| Object | Required fields |
| --- | --- |
| Root | `format` integer 1, `project` token, nonempty `assets` and `shots` arrays |
| Asset | `id`, `version`, `role`, `source` tokens and one relative `path` string |
| Shot | `id` token, `uses` nonempty list of distinct `id@version` strings |
| Receipt | `manifest` root as above, `sha256` mapping every asset ID to its 64 lowercase hex digest |

Tokens match `[A-Za-z0-9][A-Za-z0-9._-]{0,63}`. IDs are case-sensitive and unique within each collection.
One active version per asset ID. Use distinct IDs for concurrent takes. Source and role are labels supplied by the author.
Each path is relative to the manifest directory, at most 1024 characters, with printable components separated by forward slashes.
No absolute paths, empty components, dot segments, trailing periods or spaces, backslashes, colons,
double quotes, angle brackets, pipes, question marks, asterisks or reserved device names.
Case-folded NFC path collisions and symbolic links below the project root are rejected.
Keep exact spelling across transfers. Filesystem case and Unicode behavior can vary.

## Review semantics

- Files are hashed in 1 MiB blocks. The snapshot is reproducible for identical parsed input including array order and identical file bytes. Formatting of the input JSON is irrelevant.
- Verification compares assets by ID, shots by ID and references as sets. Reordering alone is ignored. A different project ID or unresolved version pin makes comparison invalid.
- `asset_issues` maps IDs to lists. File findings are `missing`, `unreadable`, `unsafe_file`, `symlink` or `unstable`. Differences are `added`, `removed`, `metadata_changed` and `content_changed`. A path, version, role or source change counts as metadata.
- `shot_edits` lists shots added, removed or assigned different references. `review_shots` includes these edits plus every shot using an affected asset in either version. An unused but listed asset can fail verification with no shots to review.
- Each valid CLI invocation emits one JSON object on stdout. Input errors use `{"ok":false,"error":"..."}`. Argument syntax errors use argparse on stderr. The CLI does not modify a failed baseline.

For example, updating the script from version 3 to 4 without updating S010 gives `version conflict in S010 for copy (pinned 3, listed 4)`. Resolve the intended take with the editor before changing pins.
