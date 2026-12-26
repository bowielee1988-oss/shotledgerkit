# Contributing

This is a private preview. External contributions open after a license is approved.
Use only original synthetic examples that can be redistributed.

## Reproduce locally

Run `./ci.sh` from a POSIX shell, or run `python3 -m unittest discover -s tests -v`.
Use `PYTHON=python3.13 ./ci.sh` to select an interpreter. No network or package installation is needed.
The CLI tests use temporary directories, invoke the script in isolated mode and assert JSON, status codes and files.

For a bug, provide OS, Python version, CLI version, a minimal fictional manifest,
the command, actual JSON and expected review list. Remove all personal identifiers.
For changes, add a failing regression test first. Keep version 1 receipts readable,
update both guides for user-visible changes and include a before/after result.
Follow [the security policy](SECURITY.md) for sensitive reports.

## 参与方式

许可证确认前仅做私有预览。使用 `./ci.sh` 运行测试。反馈时请提供操作系统、Python 与工具版本、虚构清单、复现命令、实际结果和期望重审的镜头。修复先加回归测试，涉及命令或输出变动时同步更新中英文说明。
