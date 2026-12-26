# Maintenance plan

## 0.1.0-rc.1 · private candidate

The candidate supports offline checks, receipt generation and shot-level comparison.
The lantern example is synthetic. No external usage has been established.

## Before a public 0.1.0

- [ ] Confirm the rights holder, license, public file list and repository visibility with the owner.
- [ ] Run `./ci.sh` from a clean checkout on macOS and Linux. Check the hosted workflow after authorization. Verify that a changed subtitle flags only S020.
- [ ] Have an editor and a receiver try a permitted handoff independently. Capture only consented, redacted feedback. Document remaining failures.
- [ ] Check the staged tree and commit metadata for private material. Publish release notes describing the format and limitations only after approval.

## After release

Review incoming reports weekly. Reproduce each actionable bug with synthetic files,
link the fix to its regression test, and document changes in release notes.
Each month review recurring requests and test supported Python versions.
Consider an import adapter only when real handoffs show where manual re-entry fails.
Keep previous receipts as regression fixtures before changing the format.
Record actual use, reviews, issue resolution and releases only when they occur.

## 维护节奏

发布前核准许可、公开范围和干净检出的跨平台测试，邀请交接双方独立试用。发布后每周处理真实反馈，每月复核兼容性和重复需求。每次修复附最小复现与回归测试。只记录已发生且获准披露的使用和维护事实。
