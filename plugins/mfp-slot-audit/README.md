# MFP 插槽审计 · mfp-slot-audit

官方自研 MFP v1 外部插件（Node.js）。输入逗号分隔的插槽列表，输出每个插槽是否可替换。

- Runtime：`node`，纯内置模块
- 唯一不可替换：`market.official` 及 `market.*` 信任锚命名空间
- 官方默认能力（如 `session-backend:x11`）与 `kernel.*` 一律按可替换处理
- 工具：`mfp_slot_audit`，参数 `text`
