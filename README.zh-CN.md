# ShotLedgerKit · 镜头交接校验

[English](README.md) · **0.1.0** · [MIT 许可证](LICENSE) · [依赖说明](LICENSING.md)

**接手一个剪辑目录，哪些镜头需要重审？** 例如，片尾字幕文件名没变，内容被替换了。用交接时留存的回执复核，工具会列出引用这份字幕的镜头。

只需一个 Python 文件。无需安装依赖、登录、联网或解码视频。可登记脚本、分镜、生成素材、音轨和字幕。

## 跑通两镜头样例

在 macOS 或 Linux 上准备 Python 3.10 及以上版本。在新检出的仓库根目录运行

```sh
python3 shotledgerkit.py check examples/lantern/project.json
python3 shotledgerkit.py snapshot examples/lantern/project.json --out review
python3 shotledgerkit.py verify examples/lantern/project.json review/receipt.json
```

预期返回 `"ok": true`、3 份资产、2 个镜头。新建的 `review` 目录内有两份文件。

- `receipt.json` 保存完整清单与每份文件的 SHA-256 摘要，供复核用。
- `report.md` 列出镜头、引用的版本、来源标签和文件指纹，可用 Obsidian 打开。

工具不会复制媒体，也不会覆盖已有目录。再次生成时请换一个新目录，保留原始回执。

**模拟同名替换**。以下命令只修改临时副本中的字幕。

```sh
demo=$(mktemp -d) && cp -R examples/lantern "$demo/project" &&
printf '\nRevision\n' >> "$demo/project/assets/end card.srt" &&
python3 shotledgerkit.py verify "$demo/project/project.json" review/receipt.json
```

预期退出码为 `1`。此时只需重审 S020。

```json
{"asset_issues": {"caption": ["content_changed"]}, "assets": 3, "ok": false, "review_shots": ["S020"], "shot_edits": [], "shots": 2}
```

如果修改共用脚本，两个镜头都会列入重审。即使文件内容完全一致，调整某个镜头引用的素材也会触发重审。

## 换成自己的项目

1. 将[示例清单](examples/lantern/project.json)复制到素材的上级目录。按实际情况填入项目、资产和镜头 ID。文件路径相对清单所在位置，用 `/` 分隔。来源只填 `camera-A` 或 `gen-run-07` 这类代号。`copy@3` 表示镜头明确使用 `copy` 的第 `"3"` 版，版本须与资产登记一致。
2. 用 `check` 查缺失和冲突。人工确认内容后，用 `snapshot` 留存基准。另行通过获准渠道交付清单和列明的文件，保持相对路径。
3. 接收方用 `verify` 对照单独保管的可信回执。先检查受影响镜头，再决定是否接受新版本。修改 Markdown 报告不会改变复核结果。

| 退出码 | 含义 | 处理方式 |
| --- | --- | --- |
| 0 | 检查通过、生成成功或复核一致 | 只有 verify 会对照旧回执 |
| 1 | 文件异常或检测到变化 | 看 `asset_issues`、`shot_edits`、`review_shots` |
| 2 | 输入、命令参数或读写错误 | 修正后重跑，不使用残缺输出 |

[格式与诊断](FORMAT.md) · [隐私与局限](SECURITY.md) · [测试与贡献](CONTRIBUTING.md) · [维护路线](ROADMAP.md)

仅读取清单中列出的素材。不会检查镜头顺序、编码、授权、来源真实性或成片质量。示例均为合成数据，目前没有外部采用证据。
