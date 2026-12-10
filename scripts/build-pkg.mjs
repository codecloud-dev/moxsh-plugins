#!/usr/bin/env node
// 按 catalog.json 的 entry 逐条构建 .mox 包，输出到 pkg/。
// .mox 格式（与 terminal-core/src/moxpkg.rs 同源）：未压缩 tar，含
//   manifest.json          包内清单（取自 plugins/<id>/plugin.json 原文）
//   signature              HMAC-SHA256(key, manifest.json 原始字节) 的 hex 小写
//   payload/               实际内容；本仓示例插件无二进制载荷，放一份说明
// 默认签名密钥是公开的示例值，仅用于包格式自测；目录侧的 ed25519 信任链另行负责可信发布。
import { readFileSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { createHmac, createHash } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { isSafeEntryPath } from './safe-path.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const SIGNING_KEY = process.env.MOX_PKG_SIGNING_KEY || 'moxsh-public-demo-key';
const outDir = join(root, 'pkg');
const SLOT_TYPES = ['tool','skill','command','ui','theme','keybinding','session-backend','inference-backend','renderer','provider'];
const RESERVED_PREFIXES = ['market.']; // dsh 式：唯一信任锚是官方市场；kernel.* 是可替换的官方 bundle 命名空间
const isReservedId = (id) => typeof id === 'string' && RESERVED_PREFIXES.some(p => id.startsWith(p));
const isOfficial = (e) => Array.isArray(e.tags) && e.tags.includes('official');

function tarHeader(name, size, mtime = 0) {
  const b = Buffer.alloc(512);
  const put = (s, off, len) => Buffer.from(String(s), 'utf8').copy(b, off, 0, len);
  put(name, 0, 100);
  put((0o644).toString(8).padStart(7, '0') + '\0', 100, 8);
  put('0'.padStart(7, '0') + '\0', 108, 8);
  put('0'.padStart(7, '0') + '\0', 116, 8);
  put(size.toString(8).padStart(11, '0') + '\0', 124, 12);
  put(Math.floor(mtime).toString(8).padStart(11, '0') + '\0', 136, 12);
  b.fill(0x20, 148, 156);
  put('0', 156, 1);
  put('ustar\0', 257, 6);
  put('00', 263, 2);
  put('root', 265, 32);
  put('root', 297, 32);
  let sum = 0;
  for (const byte of b) sum += byte;
  put(sum.toString(8).padStart(6, '0') + '\0 ', 148, 8);
  return b;
}

function makeTar(files) {
  const parts = [];
  for (const [name, data] of files) {
    if (!isSafeEntryPath(name)) throw new Error(`包内路径不安全：${name}`);
    parts.push(tarHeader(name, data.length), data, Buffer.alloc((512 - (data.length % 512)) % 512));
  }
  return Buffer.concat([...parts, Buffer.alloc(1024)]);
}

const catalog = JSON.parse(readFileSync(join(root, 'catalog.json'), 'utf8'));
rmSync(outDir, { recursive: true, force: true });
mkdirSync(outDir, { recursive: true });

let built = 0;
for (const entry of catalog.entries ?? []) {
  if (!isSafeEntryPath(entry.path)) throw new Error(`${entry.id}: path 不安全，拒绝打包`);
  const manifest = readFileSync(join(root, entry.path, 'plugin.json'));
  const doc = JSON.parse(manifest.toString('utf8'));
  if (doc.id !== entry.id || doc.version !== entry.version || doc.type !== entry.type) {
    throw new Error(`${entry.id}: plugin.json 与 catalog entry 身份不一致，拒绝打包`);
  }
  const signature = createHmac('sha256', SIGNING_KEY).update(manifest).digest('hex');
  const isV2 = doc.schemaVersion === '2.0' && typeof doc.entry === 'string';
  const files = [
    ['manifest.json', manifest],
    ['signature', Buffer.from(signature, 'ascii')],
  ];
  if (isV2) {
    // v2 外部插件：清单字段必须自洽，且入口源码真的进包（宿主按 runtime+entry 起进程）。
    if (typeof doc.runtime !== 'string' || !/^[A-Za-z0-9._+-]+$/.test(doc.runtime)) {
      throw new Error(`${entry.id}: v2 清单 runtime 非法，拒绝打包`);
    }
    if (!Array.isArray(doc.contributes) ||
        doc.contributes.some((c) => !c || !SLOT_TYPES.includes(c.type))) {
      throw new Error(`${entry.id}: v2 清单 contributes 含非法插槽类型，拒绝打包`);
    }
    if (typeof doc.replaceable !== 'boolean' || typeof doc.minPluginApi !== 'string') {
      throw new Error(`${entry.id}: v2 清单缺 replaceable / minPluginApi，拒绝打包`);
    }
    if (isReservedId(doc.id) && !isOfficial(entry)) {
      throw new Error(`${entry.id}: 第三方使用保留前缀，拒绝打包`);
    }
    if (isOfficial(entry) && doc.replaceable !== false) {
      throw new Error(`${entry.id}: 官方条目 replaceable 必须为 false，拒绝打包`);
    }
    for (const c of doc.contributes) {
      if (typeof c.replace === 'string' && isReservedId(c.replace) && !isOfficial(entry)) {
        throw new Error(`${entry.id}: 试图替换官方保留插槽 ${c.replace}，拒绝打包`);
      }
    }
    const entryRel = `payload/${doc.entry}`;
    if (!isSafeEntryPath(entryRel)) throw new Error(`${entry.id}: 入口路径 ${entryRel} 不安全，拒绝打包`);
    files.push([entryRel, readFileSync(join(root, entry.path, doc.entry))]);
  }
  const payload = Buffer.from(
    `# ${entry.id}\n\nThis package contains the manifest and metadata for ${entry.id} ${entry.version}.\n` +
    (isV2 ? `MFP v1 external plugin: runtime=${doc.runtime} entry=${doc.entry}\n` : ''),
    'utf8'
  );
  files.push(['payload/README.txt', payload]);
  const tar = makeTar(files);
  const name = `${entry.id}-${entry.version}.mox`;
  writeFileSync(join(outDir, name), tar);
  const sha256 = createHash('sha256').update(tar).digest('hex');
  console.log(`  ✓ pkg/${name}  size=${tar.length}  sha256=${sha256}`);
  built++;
}
console.log(`\n构建完成：${built} 个 .mox 包，输出目录 pkg/`);
