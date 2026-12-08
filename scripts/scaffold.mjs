#!/usr/bin/env node
// 极简插件脚手架：node scripts/scaffold.mjs <lang> <id> [outDir]
// lang ∈ python | sh | node；outDir 缺省为 <repo>/plugins/<id>。
// 生成 v2 清单 + 可运行入口 + README。生成物无需 SDK 依赖，直接能喂 NDJSON。
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';
import { resolve, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const LANGS = {
  python: { runtime: 'python3', entry: 'main.py', tool: 'hello_python' },
  sh:     { runtime: 'sh',      entry: 'main.sh', tool: 'hello_sh' },
  node:   { runtime: 'node',    entry: 'main.js', tool: 'hello_node' },
};
const [lang, id, outArg] = process.argv.slice(2);
const usage = () => console.error('用法：node scripts/scaffold.mjs <python|sh|node> <plugin-id> [outDir]');

if (!lang || !id || !LANGS[lang]) {
  usage();
  process.exit(1);
}
if (!/^(?!\.)[A-Za-z0-9._-]+$/.test(id)) {
  console.error(`✗ 非法插件 id：${id}（只允许字母数字与 . _ -，且不以 . 开头）`);
  process.exit(1);
}
if (/^(market|kernel)\./.test(id)) {
  console.error(`✗ ${id} 使用官方保留前缀 market./kernel.，第三方不得使用（ERR_RESERVED_SLOT）`);
  process.exit(1);
}

const cfg = LANGS[lang];
const dir = outArg ? resolve(process.cwd(), outArg) : join(root, 'plugins', id);
if (existsSync(join(dir, 'plugin.json'))) {
  console.error(`✗ ${join(dir, 'plugin.json')} 已存在，拒绝覆盖`);
  process.exit(1);
}

const CONTRIB = [{
  type: 'tool',
  name: cfg.tool,
  title: `Hello (${lang})`,
  schema: { type: 'object', properties: { who: { type: 'string' } } },
}];
const manifest = {
  schemaVersion: '2.0',
  id,
  name: id,
  version: '1.0.0',
  type: 'plugin',
  minVersion: '1.0.0',
  revokedVersions: [],
  runtime: cfg.runtime,
  entry: cfg.entry,
  contributes: CONTRIB,
  replaceable: true,
  permissions: [],
  minPluginApi: '1.0',
  author: 'local-dev',
  description: `由 scaffold 生成的 MFP v1 外部插件骨架（${cfg.runtime}）。`,
  tags: ['example', lang],
};

const PY = `#!/usr/bin/env python3
"""MFP v1 插件骨架：只改这里，协议不用改。"""
import json, sys

CONTRIBUTES = [{"type":"tool","name":"__TOOL__","title":"Hello (__LANG__)","schema":{"type":"object","properties":{"who":{"type":"string"}}}}]

def reply(mid, result):
    sys.stdout.write(json.dumps({"jsonrpc":"2.0","id":mid,"result":result}, ensure_ascii=False) + "\\n")
    sys.stdout.flush()

for line in sys.stdin:
    try:
        m = json.loads(line)
    except Exception:
        continue
    mid = m.get("id", 1)
    method = m.get("method")
    if method == "initialize":
        reply(mid, {"name":"__ID__","version":"1.0.0","contributes":CONTRIBUTES})
    elif method == "ping":
        reply(mid, "pong")
    elif method == "tool/call":
        args = (m.get("params") or {}).get("arguments") or {}
        reply(mid, {"content":[{"type":"text","text":"Hello, " + str(args.get("who","world")) + "!"}]})
    elif method in ("shutdown", "disabled"):
        break
`;

const SH = `#!/bin/sh
# MFP v1 插件骨架（纯 POSIX sh，零依赖）。stdout 只写协议行，stderr 写日志。
get_id() {
  printf '%s\\n' "$1" | sed -n 's/.*"id"[[:space:]]*:[[:space:]]*\\([0-9][0-9]*\\).*/\\1/p' | head -n 1
}
while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":{"name":"__ID__","version":"1.0.0","contributes":[{"type":"tool","name":"__TOOL__","title":"Hello (__LANG__)"}]}}\\n' "$id"
      ;;
    *'"method":"ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\\n' "$id"
      ;;
    *'"method":"shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
`;

const JS = `#!/usr/bin/env node
// MFP v1 插件骨架（Node.js，零 npm 依赖）。
const readline = require('node:readline');
const CONTRIBUTES = [{ type: 'tool', name: '__TOOL__', title: 'Hello (__LANG__)', schema: { type: 'object', properties: { who: { type: 'string' } } } }];
const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
function reply(id, result) { process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\\n'); }
rl.on('line', (line) => {
  let m; try { m = JSON.parse(line); } catch { return; }
  const id = m.id ?? 1;
  switch (m.method) {
    case 'initialize': reply(id, { name: '__ID__', version: '1.0.0', contributes: CONTRIBUTES }); break;
    case 'ping': reply(id, 'pong'); break;
    case 'tool/call': {
      const params = m.params || {}; const args = params.arguments || {};
      reply(id, { content: [{ type: 'text', text: 'Hello, ' + (args.who || 'world') + '!' }] });
      break;
    }
    case 'shutdown': case 'disabled': rl.close(); break;
  }
});
rl.on('close', () => process.exit(0));
`;

const SOURCE = { python: PY, sh: SH, node: JS }[lang]
  .replaceAll('__ID__', id).replaceAll('__TOOL__', cfg.tool).replaceAll('__LANG__', lang);

const README = `# ${id}\n\n由 \`scripts/scaffold.mjs ${lang} ${id}\` 生成的 MFP v1 外部插件骨架。\n\n` +
  `- 清单：\`plugin.json\`（schemaVersion 2.0，runtime=${cfg.runtime}，entry=${cfg.entry}）\n` +
  `- 入口：\`${cfg.entry}\` —— 逐行读 stdin NDJSON，按 \`method\` 分派\n` +
  `- 必备方法：\`initialize\` → {name, version, contributes}；\`ping\` → "pong"；\`shutdown\` → 退出\n\n` +
  `验证：\`${cfg.runtime} ${cfg.entry}\` 后喂 NDJSON；全量实测用 \`node scripts/check-examples.mjs\`。\n\n` +
  `完整指南：[docs/WRITE_A_PLUGIN.md](../../docs/WRITE_A_PLUGIN.md)\n`;

mkdirSync(dir, { recursive: true });
writeFileSync(join(dir, 'plugin.json'), JSON.stringify(manifest, null, 2) + '\n');
writeFileSync(join(dir, cfg.entry), SOURCE);
writeFileSync(join(dir, 'README.md'), README);
console.log(`✓ 已生成 ${lang} 插件骨架：${join(dir, 'plugin.json')}`);
console.log(`  ${join(dir, cfg.entry)}`);
console.log(`  ${join(dir, 'README.md')}`);
console.log('  下一步：补进 catalog.json / plugins.json，再跑 node scripts/check-schemas.mjs');
