# Privacy and trust boundaries

- Use a local, trusted, quiet folder. Review manifests before running. The CLI reads declared files and hashes their full contents without launching media tools. It never fetches a URL, scans a library, submits telemetry or copies footage.
- Receipts and reports disclose project, shot and asset IDs, source labels, roles, versions, relative paths and file digests. CLI output can contain IDs. Pseudonymize before sharing. Keep review folders outside public repositories. Treat the Markdown as untrusted text, especially with editor plugins enabled.
- Keep the original receipt in a separately trusted location. A person able to replace both receipt and files can make them agree. There is no signature, chain of custody, rights clearance or verification of the declared source. An unchanged file may still be corrupt. Unlisted files are ignored.
- Use regular files and a trusted output parent. Checks reject symlinks inside the project but cannot isolate hostile filesystem races, hard links or mounted volumes. Do not run with elevated privileges. Never verify a changing export. A write failure may leave an incomplete folder. Only use output after exit 0.
- For a sensitive bug, use the repository's private vulnerability reporting channel if enabled. Otherwise request a private contact without posting details. Share only a minimal synthetic reproducer. Never attach real media, local paths, secrets or personal data.

## 中文提示

只在可信、静止的本地目录中运行。回执含相对路径、来源、版本、ID 和摘要，分享前请脱敏。原始回执需独立保管。工具无法证明来源、授权或视觉质量，也不能防止回执与文件被一起替换。不会检查清单外的文件。请勿以管理员身份运行，不要用不受信任的共享目录做验证。敏感问题请先确认私密反馈渠道，公开讨论只用虚构样例。
