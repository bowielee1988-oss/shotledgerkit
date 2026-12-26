# Maintenance plan

## 0.1.0 · Offline handoffs

The CLI checks version pins, writes a receipt and a Markdown report, and identifies
shots affected by changes. The lantern example uses synthetic assets.
No external usage has been established.

## Next validation

- [ ] Have an editor and a receiver try an authorized handoff independently. Record only consented, redacted feedback.
- [ ] Reproduce the first reported mismatch with synthetic data and add a regression test before fixing it.
- [ ] Keep a format 1 receipt as a compatibility fixture before changing the format.

## Ongoing maintenance

Review incoming reports weekly and link each fix to its test. Each month review
recurring requests and supported Python versions. Consider an import adapter
only when real handoffs show where manual re-entry fails.

Before each release, scan the staged tree and commit metadata for private material.
Run `./ci.sh` from a clean checkout on macOS and Linux. Check the hosted workflow.
Verify that a changed subtitle flags only S020. Document changes and remaining
limitations in release notes. Record actual use, reviews and fixes only when they occur.

## 维护节奏

当前示例均为合成数据，尚无外部采用证据。下一步邀请交接双方独立试用，只记录获准披露的反馈。
每周处理真实问题，每月复核兼容性和重复需求。每次修复附最小复现与回归测试。
发布前检查敏感信息，在 macOS 和 Linux 上从干净副本运行测试，核对字幕变动只影响 S020。
