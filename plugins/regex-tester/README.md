# 正则测试 · `regex-tester`

用指定模式与 flags 测试文本，返回是否命中及全部匹配。

自研 MFP v1 外部插件：宿主以 `node main.js` 起子进程，通过 stdio NDJSON（JSON-RPC 2.0 子集）通信，零 SDK、零三方依赖。任何语言只要能读写 stdin/stdout 就能写插件。

## 贡献的插槽

| type | name | 说明 |
| --- | --- | --- |
| `tool` | `regex_test` | 正则测试 |

## 协议示例

宿主发：

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
{"jsonrpc":"2.0","id":2,"method":"tool/call","params":{"name":"regex_test","arguments":{}}}
```

插件回（逐行）：

```json
{"jsonrpc":"2.0","id":1,"result":{"name":"regex-tester","version":"1.0.0","contributes":[...]}}
{"jsonrpc":"2.0","id":2,"result":{"content":[{"type":"text","text":"..."}]}}
```

`shutdown` / `disabled` 为终止通知，插件直接退出、不回包；`enabled` 等通知无 id，无需回包。

## 替换策略

`replaceable: true`：可被后加载插件替换；被替换或禁用时，宿主按撤销栈逆序回收其贡献的插槽。官方市场 `market.official` 与 `kernel.*` 为保留前缀，恒不可替换。

详见 [MFP v1 协议](../../docs/plugin-fabric-protocol.md) 与 [写插件指南](../../docs/WRITE_A_PLUGIN.md)。
