# License decision pending

Proposed license for the original code, documentation and synthetic fixtures:
[MIT](https://choosealicense.com/licenses/mit/), subject to Bowie's final approval.
No open-source license is granted by this preview. Before public release,
confirm the rights holder, add the approved license text and update both guides.

Runtime and tests use only the host Python standard library. No interpreter,
external package, font, stock material or third-party implementation is bundled.
The proposed CI workflow references [actions/checkout](https://github.com/actions/checkout)
and [actions/setup-python](https://github.com/actions/setup-python), both MIT, by commit.
They are CI tools and are not distributed with the CLI.

建议采用 MIT，待 Bowie 最终确认权利人及许可范围。当前预览版尚未授予开源许可。
