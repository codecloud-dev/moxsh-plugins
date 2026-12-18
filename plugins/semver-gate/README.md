# 语义版本闸门 · semver-gate

官方自研 MFP v1 外部插件。严格解析 semver（含预发布优先级），对候选版本给出 `ALLOW` / `BELOW_MIN` 裁决。

- Runtime：`python3`，纯标准库
- 工具：`semver_gate`，参数 `candidate`、`minimum`
- 规则：主版本/次版本/修订号逐级比较；正式版高于同版本预发布版
- 可替换：是；官方市场 `market.official` 仍是唯一不可替换信任锚
