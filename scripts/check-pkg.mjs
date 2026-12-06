#!/usr/bin/env node
// 校验 pkg/ 下的 .mox 产物：tar 结构、包内路径、manifest 契约与签名。
// 与 build-pkg.mjs 成对使用；不依赖第三方库，CI 与本地同一份断言。
import { readFileSync, existsSync, readdirSync } from 'node:fs';
import { createHmac } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';
import { isSafeEntryPath } from './safe-path.mjs';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const SIGNING_KEY = process.env.MOX_PKG_SIGNING_KEY || 'moxsh-public-demo-key';
const outDir = join(root, 'pkg');
const catalog = JSON.parse(readFileSync(join(root, 'catalog.json'), 'utf8'));
const catalogSchema = JSON.parse(readFileSync(join(root, 'schema/catalog.schema.json'), 'utf8'));
const semverRe = new RegExp(catalogSchema.$defs.semver.pattern);

let pass = 0, fail = 0;
const ok = (cond, msg) => { if (cond) pass++; else { fail++; console.error('  ✗ ' + msg); } };

function parseTar(buf) {
  const files = new Map();
  let off = 0;
  while (off + 512 <= buf.length) {
    const h = buf.subarray(off, off + 512);
    const name = h.subarray(0, 100).toString('utf8').replace(/\0.*$/, '');
    if (!name) break;
    const magic = h.subarray(257, 263).toString('latin1');
    const sizeField = h.subarray(124, 136).toString('latin1').replace(/\0.*$/, '').trim();
    const size = parseInt(sizeField, 8);
    if (!magic.includes('ustar') || !Number.isFinite(size)) throw new Error(`坏 tar header：${name}`);
    if (!isSafeEntryPath(name)) throw new Error(`包内路径不安全：${name}`);
    files.set(name, buf.subarray(off + 512, off + 512 + size));
    off += 512 + size + ((512 - (size % 512)) % 512);
  }
  return files;
}

console.log('=== .mox 产物校验 ===');
ok(existsSync(outDir), 'pkg/ 目录不存在（先跑 node scripts/build-pkg.mjs）');
const produced = existsSync(outDir) ? readdirSync(outDir).filter((f) => f.endsWith('.mox')).sort() : [];
ok(produced.length === (catalog.entries ?? []).length,
   `产物数量 ${produced.length} 与 catalog entry 数 ${(catalog.entries ?? []).length} 不一致`);

for (const entry of catalog.entries ?? []) {
  const name = `${entry.id}-${entry.version}.mox`;
  const file = join(outDir, name);
  if (!existsSync(file)) { ok(false, `缺产物 pkg/${name}`); continue; }
  let files;
  try {
    files = parseTar(readFileSync(file));
    ok(true, `${name} tar 结构可解析`);
  } catch (e) {
    ok(false, `${name} tar 解析失败：${e.message}`);
    continue;
  }
  ok(files.has('manifest.json'), `${name} 缺 manifest.json`);
  ok(files.has('signature'), `${name} 缺 signature`);
  ok([...files.keys()].some((k) => k.startsWith('payload/')), `${name} 缺 payload/ 内容`);
  const manifestBuf = files.get('manifest.json');
  if (!manifestBuf) continue;
  let doc;
  try {
    doc = JSON.parse(manifestBuf.toString('utf8'));
    ok(true, `${name} manifest.json 是合法 UTF-8 JSON`);
  } catch (e) {
    ok(false, `${name} manifest.json 解析失败：${e.message}`);
    continue;
  }
  ok(['id', 'name', 'version', 'type'].every((k) => typeof doc[k] === 'string' && doc[k].length > 0),
     `${name} manifest 缺 id/name/version/type`);
  ok(semverRe.test(doc.version ?? ''), `${name} manifest 的 version 不是合法 semver`);
  ok(['plugin', 'skill', 'theme', 'rootfs'].includes(doc.type), `${name} manifest 的 type 非法`);
  ok(doc.id === entry.id && doc.version === entry.version && doc.type === entry.type,
     `${name} manifest 身份与 catalog entry 不一致`);
  const expected = createHmac('sha256', SIGNING_KEY).update(manifestBuf).digest('hex');
  ok((files.get('signature') ?? Buffer.alloc(0)).toString('ascii').trim() === expected,
     `${name} signature 与 manifest 原文不匹配（包被篡改或密钥不一致）`);
}

console.log(`\n结果：${pass} 通过 / ${fail} 失败`);
process.exit(fail ? 1 : 0);
