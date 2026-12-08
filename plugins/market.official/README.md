# market.official · 官方市场信任锚（保留条目）

这条目演示 MFP v1 的**不可替换**约束，不是普通社区插件：

- id 使用保留前缀 `market.`，仅官方可用；第三方条目用 `market.` / `kernel.` 前缀一律校验失败（`ERR_RESERVED_SLOT`）。
- 清单里 `replaceable: false`，任何后加载插件试图覆盖/替换/卸载它都被拒绝。
- 它内置于内核引导层，是唯一信任锚；其余一切（渲染器、会话后端、推理引擎、主题、键位……）皆可替换。

`main.sh` 只是最小协议回包示例，用于包格式与守门脚本自测；真实可信发布由签名后的 catalog 与内核引导层负责。

详见协议 [`docs/plugin-fabric-protocol.md`](../../docs/plugin-fabric-protocol.md) §0 与 [`docs/WRITE_A_PLUGIN.md`](../../docs/WRITE_A_PLUGIN.md) 的「替换机制」章节。
