> **🌐 主仓库在 GitHub** — [`codecloud-dev/moxsh-plugins`](https://mox-site.pages.dev/go?r=moxsh-plugins) 是唯一主源：Issue、Pull Request、功能讨论请统一提交到 GitHub。[Gitee 镜像](https://gitee.com/codecloud-dev/moxsh-plugins) 仅供国内高速只读访问：main 分支每次推送触发同步，另有每 6 小时兜底同步。

<p align="center"><img src="assets/logo.svg" width="128" alt="MoX"/></p>


# moxsh 插件商店

<p align="center">
  <a href="https://github.com/codecloud-dev/moxsh-plugins"><img src="https://img.shields.io/badge/MoX_Series-%E6%8F%92%E4%BB%B6%E5%95%86%E5%BA%97-8a7bff?style=for-the-badge&logo=github&logoColor=white" alt="MoX Series: 插件商店"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/JSON-Schema_%E6%A0%A1%E9%AA%8C-14181A?style=for-the-badge&logo=json&logoColor=000000" alt="JSON: Schema 校验"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/registry-%E5%AE%98%E6%96%B9_%2F_%E7%A4%BE%E5%8C%BA-14181A?style=for-the-badge&logo=npm&logoColor=CB3837" alt="registry: 官方 / 社区"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/version-1.4.0.0100-14181A?style=for-the-badge&logo=github&logoColor=37d5d3" alt="version: 1.4.0.0100"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/docs-%E4%B8%AD_%2F_EN-14181A?style=for-the-badge&logo=gitbook&logoColor=2088FF" alt="docs: 中 / EN"></a>
</p>

<p align="center">
  <a href="https://github.com/codecloud-dev/moxsh-plugins/actions/workflows/validate-schema.yml"><img src="https://img.shields.io/github/actions/workflow/status/codecloud-dev/moxsh-plugins/validate-schema.yml?branch=main&style=flat-square&label=CI" alt="CI"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/LICENSE"><img src="https://img.shields.io/github/license/codecloud-dev/moxsh-plugins?style=flat-square&color=37d5d3" alt="License"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/stargazers"><img src="https://img.shields.io/github/stars/codecloud-dev/moxsh-plugins?style=flat-square&color=ff7ac3" alt="Stars"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/commits/main"><img src="https://img.shields.io/github/last-commit/codecloud-dev/moxsh-plugins?style=flat-square&color=8a7bff" alt="Last commit"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins"><img src="https://img.shields.io/badge/format-JSON_Schema-2088FF?style=flat-square" alt="format: JSON Schema"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/pulls"><img src="https://img.shields.io/badge/PRs-welcome-8a7bff?style=flat-square&logo=github&logoColor=white" alt="PRs welcome"></a>
</p>


<p align="center"><a href="README.md">中文</a> · <a href="README.en.md">English</a></p>

> **仓库版本：1.4.0.0100**（在 1.4.0 后追加第四段 4 位小数，大改仓记 `.0100`）· 官方与社区插件的索引与清单仓库。moxsh App 的插件商店从这里读取目录，按 id 下载 `.mox` 包安装。

moxsh · 让手机上的 Linux 像 iOS 一样顺滑。

<p align="center"><img src="assets/demo.svg" width="760" alt="moxsh 插件商店动图：四张插件卡片错峰呼吸亮起，示意一键安装生态"></p>

<p><b>⭐ 如果这个插件商店对你有用,欢迎点个 <a href="https://mox-site.pages.dev/go?r=moxsh-plugins">Star</a> —— 它能让更多开发者发现 moxsh 生态!</b></p>



## 🐛 欢迎来“批斗”我

> 这是个刚起步的项目，**bug 肯定有，而且不少**。我不装完美——
> 你踩到的每一个坑、每一个槽点，都是帮我把它养好的机会。

- 💥 遇到崩溃 / 黑屏 / 跑不起来？→ [提个 Bug 报告](https://mox-site.pages.dev/go?r=moxsh-plugins&p=issues)
- 💡 有想要的功能？→ [开个需求](https://mox-site.pages.dev/go?r=moxsh-plugins&p=issues)
- 🗯️ 单纯想吐槽、挑刺？→ 也欢迎开 issue，标签随便打 😄

每个 issue 我都会看，能修的尽快修。一起把它从“能跑”养到“好用” 💪

<p>💛 觉得好用？欢迎到 <a href="https://afdian.com/a/cloudharbor">爱发电</a> 请作者喝杯咖啡 —— 国内可直接微信 / 支付宝收款，是独立开发最大的鼓励。</p>

<p align="center"><img src="assets/afdian-qr.jpg" width="200" alt="爱发电赞助码"></p>

---

<details>
<summary>📑 目录 · Contents</summary>

- [🗂️ 仓库结构](#仓库结构)
- [✍️ 写一个插件（任意语言，5 分钟）](docs/WRITE_A_PLUGIN.md)
- [🔧 App 如何消费本仓库](#app-如何消费本仓库)
- [🔹 catalog.json 字段](#catalogjson-字段)
- [📋 完整清单 `plugin.json`（作者必读）](#完整清单-pluginjson作者必读)
- [🛠️ 本地校验清单（开发者）](#本地校验清单开发者)
- [🧩 提交你的插件](#提交你的插件)
- [🗺️ 进度表 / 路线图](#进度表-路线图)
- [🔹 当前状态](#当前状态)
- [🔐 信任链与签名状态](#信任链与签名状态)

</details>

## 🗂️ 仓库结构

```text
moxsh-plugins/
├── catalog.json                    # App 直接消费的索引（顶层对象 + entries 数组）
├── plugins.json                    # 社区索引，含 repo / path / tags 等全量元数据
├── schema/
│   ├── catalog.schema.json         # catalog.json 的 JSON Schema（Draft 2020-12），供作者校验
│   └── entry-schema.json           # 单条目 / .mox 包内 manifest.json 的最小契约（必填 id/name/version/type）
├── scripts/
│   └── check-schemas.mjs           # 零依赖 Schema 契约自测（规则有效性 + 索引一致性）
├── plugins/
│   ├── hello-mox/
│   │   └── plugin.json             # 单个插件的完整清单（plugin 类型）
│   └── glass-terminal-theme/
│       └── plugin.json             # 单个插件的完整清单（theme 类型）
└── README.md
```

> **MFP v1 外部插件（schemaVersion 2.0）已上线**：插件不再只能编译进 APK。
> Python / Shell / Node / Go 等任何能读写 stdin/stdout 的进程都能当插件，宿主通过
> stdio NDJSON 调用 `initialize` / `ping` / `tool/call` / `shutdown`。
> 仓库现有 **50 个插件**：`hello-*` 三个最小示例 + 44 个自研插件（Python / Node / POSIX sh）
> + `market.official` 信任锚。全部由 [`scripts/gen_plugins.py`](scripts/gen_plugins.py) 单一真源生成。
>
> **dsh 式「一切皆插件」**：唯一不可替换的是 [`market.official`](plugins/market.official) 市场信任锚；
> 内核自带功能（清屏命令、主题、渲染器、会话/推理后端、状态栏 UI）以**官方默认 bundle**
> 注册进同一插槽表，**全部可被第三方替换**，禁用后由撤销栈自动恢复官方实现。目录里有 6 个
> 真实替换插件示范：[`alt-clear`](plugins/alt-clear)（替换 `command:clear`）、
> [`alt-theme`](plugins/alt-theme)（`theme:glass`）、[`alt-renderer`](plugins/alt-renderer)（`renderer:cpu`）、
> [`alt-session`](plugins/alt-session)、[`alt-inference`](plugins/alt-inference)、
> [`alt-statusbar`](plugins/alt-statusbar)。`kernel.*` 不再是保留前缀。
>
> 编写指南见 [`docs/WRITE_A_PLUGIN.md`](docs/WRITE_A_PLUGIN.md)，
> 协议见 [`docs/plugin-fabric-protocol.md`](docs/plugin-fabric-protocol.md)。
> 重新生成：`python3 scripts/gen_plugins.py`（幂等）。

---

## 🔧 App 如何消费本仓库

moxsh App 内 `StoreRepository.CloudStoreApi` 的行为：

- 拉取 `<base>/catalog.json`，要求**顶层是对象、内含 `entries` 数组**；
- 每条 entry **必须带 `type`**——缺失会导致 `JSONObject.getString("type")` 直接抛错、整个商店目录解析失败；
- 包下载走 `<base>/pkg/<id>.mox`。

因此对外提供索引时是 `catalog.json` + `entries`，而不是 `plugins.json` + `plugins`。`plugins.json` 是给社区/工具用的全量索引，现与 `catalog.json` 统一使用 `schemaVersion` 键（v1.0.0 起不再用旧 `schema: 2`）。

---

## 🔹 catalog.json 字段

| 字段 | 必需 | 说明 |
| --- | --- | --- |
| `id` | 是 | 插件唯一标识，仅字母数字与 `.` `_` `-`，不以 `.` 开头 |
| `name` | 是 | 展示名称 |
| `version` | 是 | 语义化版本号 |
| `type` | **是** | `plugin` / `skill` / `theme` / `rootfs`，缺此字段 App 会解析失败 |
| `author` | 否 | 作者名 |
| `description` | 否 | 详细说明，卡片展示 |
| `minAppVersion` | 否 | 要求的最低 moxsh 版本 |
| `permissions` | 否 | 权限列表 |
| `price` | 否 | 价格，`0` 为免费 |
| `purchased` | 否 | 已购标记 |
| `sizeBytes` | 否 | 包体积，卡片显示"约 x MB"（包体未就绪时为 `0` 占位） |
| `tags` | 否 | 标签数组 |
| `repository` | 否 | 源码仓库 |
| `path` | 否 | 插件清单在仓库内的相对路径 |

---

## 📋 完整清单 `plugin.json`（作者必读）

每个插件目录下的 `plugin.json` 是插件的完整清单（含兼容矩阵、分发方式、入口点、能力、授权等）。
以下字段遵循统一 Schema（完整 41 字段规范见 `moxsh-suite` 的 `spec/plugin-manifest.schema.json`）：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `schemaVersion` | string | 清单 Schema 版本，当前 `"1.0"` |
| `id` / `name` / `version` | string | 标识 / 展示名 / 语义化版本 |
| `author` | object | `{ "name": "...", "url": "..." }` |
| `description` | string | 说明 |
| `categories` / `tags` | array | 分类与标签 |
| `visibility` | string | `open-source` / `closed-source` 等 |
| `license` | object | `{ "spdx": "GPL-3.0" }` |
| `pricing` | object | `{ "model": "free" \| "paid" \| "subscription" \| "system" }` |
| `compatibility` | object | `minAppVersion` / `minPluginApi` / `supportedOs` / `requiresRoot` / `requiresProot` |
| `distribution` | object | `type`(`git`/`file`) / `channel`(`stable`/`beta`) / `autoUpdate` |
| `entrypoints` | object | 生命周期钩子，如 `{ "hooks": ["onEnable", "onApply"] }` |
| `permissions` | array | 权限声明 |
| `capabilities` | array | 能力声明 |
| `updatedAt` | string | ISO8601 更新时间 |

示例见 `plugins/hello-mox/plugin.json` 与 `plugins/glass-terminal-theme/plugin.json`。

---

## 🛠️ 本地校验清单（开发者）

仓库附带 `schema/catalog.schema.json`（整体索引）与 `schema/entry-schema.json`（单条目 / `.mox` 包内 `manifest.json` 契约）。提交前按下面顺序校验：

```bash
# 方式一（推荐，零依赖，CI 也跑这条）：规则自测 + 索引一致性
node scripts/check-schemas.mjs

# 方式二：完整 JSON Schema 引擎校验（需联网）
npx --yes @hyperjump/json-schema-cli@latest validate \
  schema/catalog.schema.json catalog.json

# 方式三：ajv-cli
npm i -g ajv-cli
ajv compile -s schema/catalog.schema.json && ajv validate -s schema/catalog.schema.json -d catalog.json
```

`check-schemas.mjs` 不只校验数据，还校验**规则本身没失效**：两份 schema 是否都带 `integrity` / `signature.keyId`、算法枚举是否与 `moxsh-suite/spec/plugin-manifest.schema.json` 同构、`planned` 条目有没有偷偷写非 0 的 `sizeBytes`、`catalog.json` 与 `plugins.json` 的 id 集合是否一致。CI 见 `.github/workflows/validate-schema.yml`。

> 注意：Schema 只校验**结构**（字段类型 / `type` 枚举 / `id` 格式）。语义正确性（如 `path` 是否真实存在、`minAppVersion` 是否合理）仍需人工/CI 复核。

---

## 🧩 提交你的插件

1. Fork 本仓库，在 `plugins/<插件 id>/` 下放 `plugin.json`；
2. 往 `plugins.json` 的 `plugins` 数组追加一条（含 `repo` / `path` / `tags`）；
3. **同步往 `catalog.json` 的 `entries` 追加一条**——App 只读这个文件，务必带 `type`；
4. 用上面的 Schema 校验 `catalog.json`；
5. 发起 Pull Request，审核通过后即上架。

> 插件须为开源、无恶意行为；上架即视为同意以仓库许可证分发。

---

## 🗺️ 进度表 / 路线图

| 模块 | 状态 | 说明 |
|------|------|------|
| 插件索引 `catalog.json` | ✅ 已发布 | 0.x 起，App 直接消费 |
| 社区索引 `plugins.json` | ✅ **1.0.0 统一** | 旧 `schema: 2` 键名已统一为 `schemaVersion` |
| 示例插件 `hello-mox` | ✅ 已发布 | `plugin` 类型 |
| 示例主题 `glass-terminal-theme` | ✅ **1.0.0 新增** | `theme` 类型，演示多类型支持 |
| `catalog.json` JSON Schema | ✅ **1.0.0 新增** | `schema/catalog.schema.json`，供作者校验 |
| 完整性 / 签名字段对齐 suite spec | ✅ **1.0.1 新增** | `integrity.checksum`、`integrity.signature`、`signingKeyId` 与 `moxsh-suite/spec/plugin-manifest.schema.json` 同构 |
| `.mox` manifest 必填约束 | ✅ **1.0.1 新增** | `schema/entry-schema.json` 强制 `id/name/version/type`，与 `terminal-core/src/moxpkg.rs` 同源 |
| Schema 契约自测 + CI | ✅ **1.0.1 新增** | `scripts/check-schemas.mjs` + `validate-schema.yml`，含负向用例验证 |
| 详细作者指南 + 字段参考 | ✅ **1.0.0 新增** | 本 README |
| `.mox` 打包接入 CI | ✅ **1.1.0 新增** | `scripts/build-pkg.mjs` 真构建 tar 包到 `pkg/`，`build-pkg.yml` 校验格式与签名后上传 artifact；目录仍标 `planned` 是因签名信任链尚未落地 |
| 终端侧消费 `integrity` 签名 | ⏳ **未迁移** | App 目前仍用共享密钥 HMAC-SHA256，未迁移到 spec 的非对称签名 / `keyId` 轮换 |
| 付费 / 订阅 / 系统内置示例 | ⏳ 规划中 | 规范已支持（`pricing` / `visibility`），待补示例 |

---

## 🔹 当前状态

`.mox` 打包已接入 CI：`build-pkg.yml` 调用 `scripts/build-pkg.mjs`，按 `catalog.json` 的 entry 逐条生成 `pkg/<id>-<version>.mox`（未压缩 tar，含 `manifest.json` / `signature` / `payload/`），再以 `scripts/check-pkg.mjs` 校验包内结构与签名，最后上传为 workflow artifact。本地可复现：`node scripts/build-pkg.mjs && node scripts/check-pkg.mjs`。

`catalog.json` 里两条 entry 仍标 `packageStatus: "planned"`、`sizeBytes: 0`：CI 能产出并校验包体，但目录侧的 ed25519 签名信任链与发布流程尚未接入，不能把「构建成功」写成「已可安装」。App 点安装仍提示「包源未配置」，属预期表现。

Schema 侧已把 `integrity`（`checksum` + `signature`）与 `signingKeyId` 补齐并对齐 `moxsh-suite` 的非对称签名规格，但**这只是契约先行**：终端侧 `StoreRepository` 仍在使用共享密钥 HMAC-SHA256，尚未迁移到 `ed25519` / `keyId` 轮换，也没有校验 `timestamp` 过期/撤销。这是已知差距，不是设计选择；详见 `moxsh-terminal/SECURITY.md`。

---

## 🔐 信任链与签名状态

> 本节明确插件体系的信任根与签名能力的**真实状态**（已落地 / 规划中如实标注），
> 完整规范见 [`docs/mcp-bridge.md`](docs/mcp-bridge.md) 与 [`docs/plugin-fabric-protocol.md`](docs/plugin-fabric-protocol.md)。

- **唯一不可替换信任锚 = `market.official`**：它是内核引导层的安全根，是所有其他插件的来源与校验基准。任何覆盖/替换/卸载它的请求一律 `ERR_RESERVED_SLOT`。除此之外**一切皆可替换**，包括官方自研能力（以 `mox-labs` 身份注册进同一插槽表，禁用后由撤销栈恢复），这正是 dsh 式「一切皆插件」。
- **签名算法 = ed25519 + keyId（规划中）**：目标是用 ed25519 私钥对清单签名，写入 `integrity.signature` 与 `signingKeyId`；宿主用内置信任锚提供的公钥按 `keyId` 验签，失败即拒绝安装、不降级。
- **keyId 轮换与撤销（规划中）**：公钥集合随版本演进，旧 keyId 仅用于验签历史版本；`revokedVersions` 命中或 keyId 被撤销时拒绝安装/回滚；签名时间戳过期需重新签发。

| 能力 | 状态 |
| --- | --- |
| `.mox` 包格式 + HMAC 自测签名（公开示例密钥） | ✅ 已落地（**非信任链**） |
| `integrity` / `signingKeyId` 字段契约对齐 suite spec | ✅ 已落地（契约先行） |
| 禁止回滚（`minVersion` / `revokedVersions`）守门 | ✅ 已落地 |
| ed25519 + keyId 非对称验签 | ⏳ 规划中（终端未迁移） |
| keyId 轮换 / 撤销 / 时间戳校验 | ⏳ 规划中 |

> 因此新增插件（含自研 `mox.mcp-bridge`）在签名链落地前一律 `packageStatus: "planned"` / `sizeBytes: 0`，不伪造可安装状态。

---

moxsh · 让手机上的 Linux 像 iOS 一样顺滑。
