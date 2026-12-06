> **🌐 Canonical repository is on GitHub** — [`codecloud-dev/moxsh-plugins`](https://mox-site.pages.dev/go?r=moxsh-plugins) is the single source of truth: please file all issues and pull requests there. The [Gitee mirror](https://gitee.com/codecloud-dev/moxsh-plugins) is a read-only copy synced on every push to `main`, with a 6-hourly fallback, for faster access in mainland China.

<p align="center"><img src="assets/logo.svg" width="128" alt="MoX"/></p>


# moxsh Plugin Store

<p align="center">
  <a href="https://github.com/codecloud-dev/moxsh-plugins"><img src="https://img.shields.io/badge/MoX_Series-%E6%8F%92%E4%BB%B6%E5%95%86%E5%BA%97-8a7bff?style=for-the-badge&logo=github&logoColor=white" alt="MoX Series: 插件商店"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/JSON-Schema_%E6%A0%A1%E9%AA%8C-14181A?style=for-the-badge&logo=json&logoColor=000000" alt="JSON: Schema 校验"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/registry-%E5%AE%98%E6%96%B9_%2F_%E7%A4%BE%E5%8C%BA-14181A?style=for-the-badge&logo=npm&logoColor=CB3837" alt="registry: 官方 / 社区"></a>
  <a href="https://github.com/codecloud-dev/moxsh-plugins/blob/main/README.md"><img src="https://img.shields.io/badge/version-1.1.0-14181A?style=for-the-badge&logo=github&logoColor=37d5d3" alt="version: 1.1.0"></a>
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

<p align="center"><a href="README.md">中文</a> · <b>English</b></p>

> **Repo version: 1.1.0** · The index and catalog repo for official and community plugins. The moxsh App reads its catalog from here and installs `.mox` packages by `id`.

moxsh · a Linux terminal on your phone that feels as smooth as iOS.

<p align="center"><img src="assets/demo.svg" width="760" alt="moxsh plugin store animation: four plugin cards light up in sequence, hinting at one-tap install"></p>

<p align="center"><b>⭐ If this plugin store is useful to you, please give it a <a href="https://mox-site.pages.dev/go?r=moxsh-plugins">Star</a> — it helps more developers discover the moxsh ecosystem!</b></p>



## 🐛 Welcome to roast me

> This is an early-stage project — **bugs exist, and probably plenty of them.** I'm not pretending it's perfect.
> Every pitfall you hit and every gripe you have is a chance to help make it better.

- 💥 Crashed / black screen / won't run? → [File a bug report](https://mox-site.pages.dev/go?r=moxsh-plugins&p=issues)
- 💡 Want a feature? → [Open a feature request](https://mox-site.pages.dev/go?r=moxsh-plugins&p=issues)
- 🗯️ Just want to rant or nitpick? → Issues are welcome too, label it whatever 😄

I read every issue and fix what I can, fast. Let's grow this from "runs" to "delightful" 💪

<p align="center">💛 Found it useful? <a href="https://afdian.com/a/cloudharbor">Buy the author a coffee on AfDian</a> — CN payments (WeChat / Alipay) supported, the biggest encouragement for an indie dev.</p>

<p align="center"><img src="assets/afdian-qr.jpg" width="200" alt="Afdian sponsorship QR code"></p>

---

<details>
<summary>📑 Contents</summary>

- [🗂️ Repo structure](#repo-structure)
- [🔧 How the App consumes this repo](#how-the-app-consumes-this-repo)
- [🔹 catalog.json fields](#catalogjson-fields)
- [📋 Full manifest `plugin.json` (authors must read)](#full-manifest-pluginjson-authors-must-read)
- [🛠️ Local validation (developers)](#local-validation-developers)
- [🧩 Submit your plugin](#submit-your-plugin)
- [🗺️ Roadmap](#roadmap)
- [🔹 Current status](#current-status)

</details>

## 🗂️ Repo structure

```text
moxsh-plugins/
├── catalog.json                    # Index consumed directly by the App (top-level object + entries array)
├── plugins.json                   # Community index with full metadata (repo / path / tags …)
├── schema/
│   ├── catalog.schema.json         # JSON Schema (Draft 2020-12) for catalog.json, for author validation
│   └── entry-schema.json           # Minimal contract for a single entry / in-package `.mox` manifest.json (requires id/name/version/type)
├── scripts/
│   └── check-schemas.mjs           # Zero-dependency Schema contract self-test (rule validity + index consistency)
├── plugins/
│   ├── hello-mox/
│   │   └── plugin.json           # One plugin's full manifest (plugin type)
│   └── glass-terminal-theme/
│       └── plugin.json            # One plugin's full manifest (theme type)
└── README.md
```

---

## 🔧 How the App consumes this repo

Behavior of `StoreRepository.CloudStoreApi` inside the moxsh App:

- Fetches `<base>/catalog.json`, expecting a **top-level object containing an `entries` array**;
- Every entry **must carry a `type`** — missing it makes `JSONObject.getString("type")` throw and the whole catalog fail to parse;
- Package download goes through `<base>/pkg/<id>.mox`.

So the public index is `catalog.json` + `entries`, not `plugins.json` + `plugins`. `plugins.json` is the full community/tooling index and now shares the `schemaVersion` key with `catalog.json` (since v1.0.0 the old `schema: 2` key is gone).

---

## 🔹 catalog.json fields

| Field | Required | Notes |
| --- | --- | --- |
| `id` | yes | Unique plugin id; alphanumerics plus `.` `_` `-`, not starting with `.` |
| `name` | yes | Display name |
| `version` | yes | Semver |
| `type` | **yes** | `plugin` / `skill` / `theme` / `rootfs`; missing it breaks App parsing |
| `author` | no | Author name |
| `description` | no | Long description, shown on the card |
| `minAppVersion` | no | Minimum moxsh version required |
| `permissions` | no | Permission list |
| `price` | no | Price; `0` means free |
| `purchased` | no | Purchased flag |
| `sizeBytes` | no | Package size, shown as "about x MB" (placeholder `0` until built) |
| `tags` | no | Tag array |
| `repository` | no | Source repo |
| `path` | no | Relative path of the manifest inside the repo |

---

## 📋 Full manifest `plugin.json` (authors must read)

Each plugin's `plugin.json` is its full manifest (compatibility matrix, distribution, entrypoints, capabilities, licensing, …). The fields follow a unified Schema (full 41-field spec: `moxsh-suite`'s `spec/plugin-manifest.schema.json`):

| Field | Type | Notes |
| --- | --- | --- |
| `schemaVersion` | string | Manifest Schema version, currently `"1.0"` |
| `id` / `name` / `version` | string | id / display name / semver |
| `author` | object | `{ "name": "...", "url": "..." }` |
| `description` | string | Description |
| `categories` / `tags` | array | Categories and tags |
| `visibility` | string | `open-source` / `closed-source` … |
| `license` | object | `{ "spdx": "GPL-3.0" }` |
| `pricing` | object | `{ "model": "free" \| "paid" \| "subscription" \| "system" }` |
| `compatibility` | object | `minAppVersion` / `minPluginApi` / `supportedOs` / `requiresRoot` / `requiresProot` |
| `distribution` | object | `type`(`git`/`file`) / `channel`(`stable`/`beta`) / `autoUpdate` |
| `entrypoints` | object | Lifecycle hooks, e.g. `{ "hooks": ["onEnable", "onApply"] }` |
| `permissions` | array | Permission declarations |
| `capabilities` | array | Capability declarations |
| `updatedAt` | string | ISO8601 update time |

See `plugins/hello-mox/plugin.json` and `plugins/glass-terminal-theme/plugin.json` for examples.

---

## 🛠️ Local validation (developers)

The repo ships `schema/catalog.schema.json` (the whole index) and `schema/entry-schema.json` (single entry / in-package `.mox` `manifest.json` contract). Validate before submitting, in this order:

```bash
# Option 1 (recommended, zero-dependency, also runs in CI): rule self-test + index consistency
node scripts/check-schemas.mjs

# Option 2: full JSON Schema engine validation (needs network)
npx --yes @hyperjump/json-schema-cli@latest validate \
  schema/catalog.schema.json catalog.json

# Option 3: ajv-cli
npm i -g ajv-cli
ajv compile -s schema/catalog.schema.json && ajv validate -s schema/catalog.schema.json -d catalog.json
```

`check-schemas.mjs` doesn't just validate data — it also verifies **the rules themselves haven't drifted**: both schemas carry `integrity` / `signature.keyId`, the algorithm enums are isomorphic to `moxsh-suite/spec/plugin-manifest.schema.json`, `planned` entries don't sneak in a non-zero `sizeBytes`, and the `id` sets of `catalog.json` and `plugins.json` match. CI: `.github/workflows/validate-schema.yml`.

> Note: the Schema only validates **structure** (field types / `type` enum / `id` format). Semantic correctness (e.g. whether `path` really exists, whether `minAppVersion` is sensible) still needs human/CI review.

---

## 🧩 Submit your plugin

1. Fork this repo, drop a `plugin.json` under `plugins/<plugin id>/`;
2. Append one entry to `plugins.json`'s `plugins` array (with `repo` / `path` / `tags`);
3. **Also append one entry to `catalog.json`'s `entries`** — the App only reads this file, and it must carry `type`;
4. Validate `catalog.json` with the Schema above;
5. Open a Pull Request; it goes live after review.

> Plugins must be open-source and free of malicious behavior; publishing implies consent to redistribute under the repo license.

---

## 🗺️ Roadmap

| Module | Status | Notes |
|------|------|------|
| Plugin index `catalog.json` | ✅ released | Consumed by the App since 0.x |
| Community index `plugins.json` | ✅ **unified at 1.0.0** | old `schema: 2` key unified to `schemaVersion` |
| Sample plugin `hello-mox` | ✅ released | `plugin` type |
| Sample theme `glass-terminal-theme` | ✅ **new in 1.0.0** | `theme` type, demonstrates multi-type support |
| `catalog.json` JSON Schema | ✅ **new in 1.0.0** | `schema/catalog.schema.json`, for author validation |
| `.mox` manifest entry Schema | ✅ **new in 1.0.1** | `schema/entry-schema.json` enforces `id/name/version/type`, same source as `terminal-core/src/moxpkg.rs` |
| Integrity / signature fields aligned to suite spec | ✅ **new in 1.0.1** | `integrity.checksum`, `integrity.signature`, `signingKeyId` isomorphic to `moxsh-suite/spec/plugin-manifest.schema.json` |
| Schema contract self-test + CI | ✅ **new in 1.0.1** | `scripts/check-schemas.mjs` + `validate-schema.yml`, with negative-case coverage |
| Detailed author guide + field reference | ✅ **new in 1.0.0** | this README |
| `.mox` packaging in CI | ✅ **new in 1.1.0** | `scripts/build-pkg.mjs` produces real tar packages in `pkg/`; `build-pkg.yml` verifies structure/signature and uploads an artifact; catalog entries stay `planned` until the signing trust chain lands |
| Terminal-side `integrity` signature consumption | ⏳ not migrated | App still uses shared-key HMAC-SHA256, not yet migrated to asymmetric signing / `keyId` rotation |
| Paid / subscription / system-builtin samples | ⏳ planned | spec already supports (`pricing` / `visibility`), samples pending |

---

## 🔹 Current status

`.mox` packaging is wired into CI: `build-pkg.yml` runs `scripts/build-pkg.mjs` to build `pkg/<id>-<version>.mox` for each catalog entry (uncompressed tar with `manifest.json`, `signature` and `payload/`), verifies it with `scripts/check-pkg.mjs`, then uploads a workflow artifact. Reproduce locally with `node scripts/build-pkg.mjs && node scripts/check-pkg.mjs`.

Catalog entries remain `packageStatus: "planned"` with `sizeBytes: 0`: the CI can build and verify packages, but the catalog-side ed25519 signing trust chain and release flow are not in place, so a successful build is not the same as an installable release. Tapping install still shows "package source not configured" — expected behavior.

---

moxsh · a Linux terminal on your phone that feels as smooth as iOS.
