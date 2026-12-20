# 更新日志 · moxsh-plugins

> 格式基于 [Keep a Changelog](https://keepachangelog.com/zh-CN/1.1.0/)，版本号遵循[语义化版本](https://semver.org/lang/zh-CN/)。

本文件记录**显著的**用户可见变更。琐碎的排版、内部重构、CI 微调不单独列条目；完整逐笔记录请看 [提交历史](../../commits/main) 与 [Releases](../../releases)。

## [1.4.0.0100] - 2026-12-20

> 版本规则：在 1.4.0 后追加第四段 4 位小数；本仓为大改仓，记 `.0100`。历史版本不回退。

### 新增

- **MCP 桥接规范文档** `docs/mcp-bridge.md`：给出 MCP ↔ MFP 协议映射（initialize / tools/list / tools/call / notifications）、信任边界（仅 `market.official` 是不可替换信任锚）、ed25519 + keyId 签名校验流程，以及 Python / Node / Shell 三种语言无关的桥接实现骨架。
- **自研插件 `mox.mcp-bridge`**：把 MCP 工具声明映射为 MFP `tool` 插槽，提供 `describe` / `list` / `call` 三个动作，支持从宿主 `initialize` 注入的 MCP server 清单枚举与调用工具；纯标准库、零依赖、可替换（`mox-labs` 非 official），sign 链未落地前 `packageStatus: planned` / `sizeBytes: 0`。
- **信任锚说明**：README 新增「信任链与签名状态」小节，明确 `market.official` 是唯一不可替换信任锚、ed25519 + keyId 非对称签名与 keyId 轮换/撤销的规划状态（已落地 / 规划中如实标注）。

### 变更

- 仓库版本由 `1.4.0` 扩展为 `1.4.0.0100`：`catalog.json` / `plugins.json` 的 `repoVersion` 与 README 徽章同步；生成器 `scripts/gen_plugins.py` 的 `REPO_VERSION` / `UPDATED` 常量同步，避免将来重跑把版本回退到 1.3.0。

### 验证

- 六套守门脚本全绿：`check-schemas` 2399+ 通过、`check-plugin-policy` 182+ 通过、`check-validators` 23 通过、`check-examples` 570+ 通过、`check-scaffold` 28 通过、`build-pkg` + `check-pkg` 全部通过。

## [1.4.0] - 2026-12-18

### 新增

- **4 个自研 MFP v1 插件**：目录从 56 扩到 60 个，新增 `json-flatten`（Python 嵌套 JSON 扁平化）、`semver-gate`（Python 严格 semver 闸门）、`mfp-slot-audit`（Node 插槽可替换性审计）、`sys-info-lite`（纯 POSIX sh 系统信息）。四者均通过真实子进程 NDJSON 握手、ping、tool/call、shutdown 实测。
- 四份插件均标记为 `mox-labs` 而非 `official`：按 dsh 模型，只有 `market.official` 是不可替换信任锚，其余官方自研能力默认可替换，禁用后由 UndoStack 逆序回滚。

### 验证

- 五套守门全绿：`check-schemas` 2399 通过、`check-plugin-policy` 182 通过、`check-validators` 23 通过、`check-examples` 569 通过、`build-pkg` 60 个 `.mox` 包全部重建。

## [1.3.0] - 2026-12-12

### 新增

- **6 个 MFP 治理插件**：目录从 50 扩到 56 个。新增 `mfp-profile-lint`（Profile 合法性）、`mfp-bundle-plan`（Bundle 叠加与撤销顺序）、`mfp-slot-diff`（插槽 owner 差异）、`mfp-manifest-check`（清单体检）、`alt-input`（替换 `command:input`）、`alt-market-ui`（替换 `ui:marketplace`）。
- **生成器自愈**：`scripts/gen_plugins.py` 现在会整体刷新已存在 id 的索引条目，不再让修正后的清单与 `catalog.json` / `plugins.json` 漂移。

### 验证

- 六套守门脚本全绿：`check-schemas` 2243 通过、`check-examples` 531 通过、`check-plugin-policy` 174 通过、`check-validators` 23 通过、`check-scaffold` 28 通过。
- `build-pkg` + `check-pkg`：56 个 `.mox` 包全部重建并通过 1102 条校验。

## [1.2.0] - 2026-12-10

### 新增

- **32 个自研插件**：目录从 18 扩到 50 个。新增 Python 工具 19 个（`json-min`/`json-keys`/`json-validate`/`text-reverse`/`text-trim`/`text-case`/`word-count`/`hash-sha512`/`hash-md5`/`base64-decode`/`url-encode`/`regex-find`/`csv-json`/`num-base`/`uuid-validate`/`json-diff-deep`/`text-indent`/`time-format`/`random-pick`）、Node 4 个（`js-string-template`/`js-url-query`/`js-json-path`/`js-time-ago`）、POSIX sh 3 个（`sh-lines`/`sh-which`/`sh-env-filter`），以及 6 个**官方功能替换插件**（见下）。
- **dsh 式官方功能替换实证**：`alt-clear`/`alt-theme`/`alt-renderer`/`alt-session`/`alt-inference`/`alt-statusbar` 分别声明 `replace` 指向官方默认 bundle 插槽（`command:clear`/`theme:glass`/`renderer:cpu`/`session-backend:ssh`/`inference-backend:llama-cpp`/`ui:statusbar`），真实演示「官方功能也能被替换、禁用后恢复」。
- **单一真源生成器入库**：`scripts/gen_plugins.py` 一次定义同时产出 50 个插件目录的清单/入口/README 与两份索引，幂等、零漂移。

### 变更

- **保留策略收紧为唯一信任锚**：`kernel.*` 不再是保留前缀（它是可替换的官方 bundle 命名空间）；四套校验脚本的 `RESERVED_PREFIXES` 统一改为仅 `market.`，并把「替换内核保留插槽被拒」的策略向量改为「替换官方默认渲染器允许」。
- 协议文档 `docs/plugin-fabric-protocol.md` 同步为 dsh Bundle 模型（三角色 + 官方默认 bundle 插槽表）。

### 验证

- 六套校验全绿：`check-schemas` / `check-plugin-policy`（158 断言）/ `check-validators` / `check-examples` / `check-scaffold` / `safe-path`。
- `build-pkg` + `check-pkg`：50 个 `.mox` 包全部构建并通过 982 条校验。
- 生成器幂等：重复运行字节级一致；SHA-512("abc") 与 NIST 向量一致。

## [1.1.1] - 2026-12-08

### 新增

- **12 个自研 MFP v1 实用插件**：从单一真源生成，覆盖 Python / Node / POSIX sh 三种运行时，全部真跑通过 `initialize` / `ping` / `tool/call` / `shutdown`。
  - Python：`json-fmt`（JSON 美化校验）、`text-stats`（字符/词/行/字节统计）、`hash-util`（SHA-256/SHA-1/MD5）、`base64-util`（编解码 + URL-safe）、`uuid-gen`（批量 v4 UUID）、`url-parse`（scheme/host/port/path/query/fragment 拆解）。
  - Node：`regex-tester`（正则匹配实测）、`case-convert`（camel/snake/kebab/upper/lower 互转）、`json-diff`（顶层键增删改对比）。
  - POSIX sh：`env-lookup`（用 `printenv` 查环境变量，无 `eval` 注入面）、`epoch-convert`（秒级时间戳转 UTC）、`string-util`（字符串长度）。
- **单一真源生成**：新增 `scripts` 外的离线生成器从一份定义同时产出 catalog 条目、`plugins.json` 条目与每份 `plugin.json`，三方字段零漂移。
- **校验器沙箱自适应**：`check-validators.mjs` 的沙箱文件清单改为从 `catalog.json` 的 `entry.path` 推导，新增插件不再需要手改白名单，避免控制组假红。

### 修复

- Shell 插件的 `initialize` 回包不再用 HTML 实体转义（`&quot;` 会产出非法 JSON），改为单引号内原样保留双引号；`get_str` 辅助函数改为按传入字段名取值。

## [1.1.0] - 2026-12-05

### 新增

- **`.mox` 打包接入 CI**：`scripts/build-pkg.mjs` 按 `catalog.json` 逐条构建未压缩 tar 包（含 `manifest.json` / `signature` / `payload/`）到 `pkg/`，`scripts/check-pkg.mjs` 校验 tar 结构、包内路径、manifest 契约与 HMAC 签名；`.github/workflows/build-pkg.yml` 在 push / PR 真构建、真校验并上传 artifact。产物目录加入 `.gitignore`，不入库。
- **Schema 覆盖面扩展**：`catalog.schema.json` 的 `entry.path` 写入与 `safe-path.mjs` 同构的 `pattern` + `not` 双约束；`check-schemas.mjs` 新增断言校验双判定一致性，以及两份 schema 的 `type` / `id` / `revokedVersions` / `packageStatus` 对齐。

### 修复 / 核验

- 核验 1.0.6 的路径穿越修复：9 条 `safe-path` 断言真跑全过；新增 2 条负向回归（catalog 改成穿越路径、schema 的 `path.not` 被删），校验器按预期拒绝。
- 核验 1.0.5 的索引漂移守门：`repoVersion` / `updated` 双索引一致性真跑通过。
- 目录版本 1.0.6 → 1.1.0，`catalog.json` / `plugins.json` 的 `repoVersion` 与 `updated` 同步为 `2026-12-05`，README 中英徽章与版本说明对齐。
- `dependabot.yml` 核验：v2 / github-actions monthly 已在位；本仓无 `package.json`，不添加无意义的 npm ecosystem。
- 更正 1.0.4 段里负向用例数目描述（实际 15 条，非 12 条）。

### 验证

- `node scripts/check-schemas.mjs` EXIT=0：**107 通过 / 0 失败**。
- `node scripts/check-safe-path.test.mjs` EXIT=0：9 条断言全过。
- `node scripts/check-plugin-policy.mjs` EXIT=0：**36 通过 / 0 失败**。
- `node scripts/check-validators.mjs` EXIT=0：**17 负向用例全部按预期拒绝**。
- `node scripts/build-pkg.mjs` EXIT=0：真产出 2 个 `.mox`（`hello-mox-1.0.1.mox` 4608 B、`glass-terminal-theme-1.0.1.mox` 5120 B）。
- `node scripts/check-pkg.mjs` EXIT=0：**22 通过 / 0 失败**。

## [1.0.6] - 2026-12-03

### 修复

- **安全：catalog entry.path 防路径穿越**：此前 `path` 未做安全校验，`join(root, path)` 遇到 `../../x` 会读到仓库外文件；现统一走 `scripts/safe-path.mjs` 判定（拒绝绝对路径、`..`、空段、反斜杠），新增 9 条断言并纳入 CI。同步修复 validators/bench 的临时目录复制清单。

## [1.0.5] - 2026-11-21

### 修复

- **两份索引漂移可被守门抓到**：`check-schemas.mjs` 现在逐 id 比对 `catalog.json` 与 `plugins.json` 的 `updated`/`repoVersion`，避免目录数据改了一边忘改另一边。
- **校验器负向探针补上「updated 漂移 / 非法日期」两类真实回滚路径**，防止 schema 约束被弱化后 CI 仍然假绿。
## [1.0.4] - 2026-11-19

> 目录数据此前已标到 `1.0.3` 但 CHANGELOG 未留段，本次不倒填无依据内容；按当前目录真实版本 `1.0.4` 发版并补齐变更记录。仓库版本、`catalog.json` / `plugins.json` 的 `repoVersion`、`updated` 与 README 中英徽章全部对齐。

### 修复

- **Schema 的 semver 约束可被绕过**：`entry-schema.json` 旧内联正则结尾无 `$`，`1.0.1garbage`、`1.0.1;rm -rf /` 都能通过；`catalog.schema.json` 的 `entry.version` 干脆没有 semver 约束。现两份 schema 统一 `$ref` 到同一 `#/$defs/semver` 完整锚定定义，校验器新增负向探针直接拿 schema 里的真实 pattern 反证严格性，防一侧收紧一侧漂移。
- **三方一致性存在假绿**：旧 `check-schemas.mjs` 只比 `minVersion` / `revokedVersions`；把包内 `plugin.json` 的 `id` 改成 `spoofed-id`、`version` 改成 `9.9.9`、`type` 改成 `rootfs`，仍是 58/0 全过。现逐 id 核对 id / version / type，并检测重复 id / 重复 path、当前版本落在自身撤销名单、两份索引重复条目。
- **插件包类型缺失**：`hello-mox` / `glass-terminal-theme` 的 `plugin.json` 补 `type` 字段，与目录项一致。
- **Gitee 镜像说明过时**：README 中英从「每小时同步」改为与现有 workflow 一致的「main 每次推送触发 + 6 小时兜底」。

### 新增

- `scripts/check-validators.mjs`：零依赖负向回归，真注入 15 类篡改（冒名 id / 版本漂移 / 类型漂移 / 文件缺失 / 自我撤销 / 重复 id / 弱 semver / schema 退化等），断言校验器必须拒绝，避免「校验器自己没被校验」。
- `scripts/bench-check.mjs`：生成 N 条自洽合成 catalog，在临时目录真跑校验器三轮取中位数；基准不设性能阈值，只输出真实机器数字。本机 N=200 实测：中位 **31.2 ms**、约 **6413 entries/s**（随负载波动）。

### 验证

- `node scripts/check-schemas.mjs` EXIT=0：**87 通过 / 0 失败**。
- `node scripts/check-plugin-policy.mjs` EXIT=0：**36 通过 / 0 失败**。
- `node scripts/check-validators.mjs` EXIT=0：**15 负向用例全部按预期拒绝**。
- `node scripts/bench-check.mjs 200` EXIT=0：`validatorExit=0`，中位 31.2 ms / 6413 entries/s。

## [1.0.2] - 2026-11-14

### 变更 / 目录更新

- **仓库版本 1.0.1 → 1.0.2**，`catalog.json` / `plugins.json` 的 `repoVersion` 与 `updated` 日期同步更新；README.md 与 README.en.md 的版本徽章及「仓库版本」说明对齐为 1.0.2。
- **文档补全**：README.en.md 此前落后于中文版，本次补齐 `schema/entry-schema.json`、`scripts/check-schemas.mjs` 的目录结构说明、本地校验清单（含零依赖自测命令与 integrity/signature 规则校验说明），以及 1.0.1 的路线图条目（完整性/签名字段对齐 suite spec、`.mox` manifest 必填约束、Schema 自测 + CI）。
- **文档修正**：CONTRIBUTING.md「本地验证」表补上 CI 实际运行的 `node scripts/check-schemas.mjs` 命令条目，并标注 `entry-schema.json` 的字段约束。
- 说明：目录内两个第一方示例插件（`hello-mox`、`glass-terminal-theme`）版本号维持 1.0.1，二者均为本仓内置 demo、无外部可查版本源，版本与文件内一致，未做无依据修改。

## [Unreleased]

> 尚未发布的改动合并后写在这里，发布时归入对应版本段落。

### 新增 / 修复 / 变更

- **信任链落地**：`catalog.schema.json` 新增条件校验——`packageStatus=available/yanked` 的条目必须带 `integrity`（checksum+签名）与 `signingKeyId`，planned 占位仍可缺省（避免「签名清单只是摆设」，又不破坏现有占位条目）。
- 新增零依赖签名工具 `scripts/signing.mjs`（Node 内置 ed25519）：`keygen` / `sign` / `verify` / `check-catalog`，私钥写入 `keys/` 并加入 .gitignore 绝不入库，公钥内置进 App 作信任根。
- `catalog.schema.json` 新增 `channel`（stable/beta/nightly）与 `downloadCount` 字段，配合既有 minVersion/revokedVersions 支撑自动更新与回滚拦截。
- 说明：包内 `entry-schema.json` 的 integrity 保持 advisory（包由作者生成、不能自证可信），强制校验放在可信的 catalog 侧——这是正确的信任链分层，不盲目把 integrity 塞进包内 required。

## 历史版本

历史变更请看 [Releases 页面](../../releases)；本文件自 2026-11-11 起统一维护，此前条目不再补录，避免与发布记录产生两个互相矛盾的版本来源。

---

**条目写法**：`### 新增` / `### 修复` / `### 变更` / `### 移除` / `### 安全`，每条一句话说清「用户能感知到什么变化」，涉及破坏性变更必须以 **`BREAKING`** 开头标出。
