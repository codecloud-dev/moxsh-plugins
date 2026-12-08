#!/usr/bin/env node
// 脚手架自测：用 scaffold.mjs 在临时目录生成 python/sh/node 三种骨架，
// 校验 v2 清单合法，并真起进程喂 initialize/ping/shutdown；同时验证保留前缀被拒。
// 运行：node scripts/check-scaffold.mjs
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, existsSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const script = join(root, 'scripts/scaffold.mjs');
const SLOT_TYPES = ['tool','skill','command','ui','theme','keybinding','session-backend','inference-backend','renderer','provider'];
let pass = 0, fail = 0;
const ok = (cond, msg) => {
  if (cond) { pass++; console.log('  ✓ ' + msg); }
  else { fail++; console.error('  ✗ ' + msg); }
};
const temp = mkdtempSync(join(tmpdir(), 'moxsh-scaffold-'));

function runProcess(runtime, entry, cwd) {
  return new Promise((resolve, reject) => {
    const child = spawn(runtime, [entry], { cwd, stdio: ['pipe', 'pipe', 'pipe'] });
    let out = '', done = false;
    child.stdout.setEncoding('utf8');
    child.stdout.on('data', (d) => { out += d; });
    const timer = setTimeout(() => {
      if (done) return;
      done = true; child.kill('SIGKILL'); reject(new Error('超时'));
    }, 5000);
    child.on('error', (e) => { if (!done) { done = true; clearTimeout(timer); reject(e); } });
    child.on('close', (code) => { if (!done) { done = true; clearTimeout(timer); resolve({ code, out }); } });
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {} }) + '\n');
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 2, method: 'ping', params: {} }) + '\n');
    child.stdin.write(JSON.stringify({ jsonrpc: '2.0', id: 3, method: 'shutdown', params: {} }) + '\n');
    child.stdin.end();
  });
}

try {
  console.log('=== scaffold 生成 + 清单校验 + 进程实测 ===');
  for (const [lang, runtime, entry] of [['python','python3','main.py'], ['sh','sh','main.sh'], ['node','node','main.js']]) {
    const dir = join(temp, `demo-${lang}`);
    const id = `demo-${lang}`;
    const r = spawnSync(process.execPath, [script, lang, id, dir], { encoding: 'utf8' });
    ok(r.status === 0, `${lang}: scaffold 退出码 0`, (r.stderr || '').trim());
    if (r.status !== 0) continue;
    ok(existsSync(join(dir, 'plugin.json')) && existsSync(join(dir, entry)) && existsSync(join(dir, 'README.md')),
       `${lang}: 生成 plugin.json / ${entry} / README.md`);
    const m = JSON.parse(readFileSync(join(dir, 'plugin.json'), 'utf8'));
    ok(m.schemaVersion === '2.0' && m.id === id && m.runtime === runtime && m.entry === entry,
       `${lang}: v2 清单身份与 runtime/entry 正确`);
    ok(Array.isArray(m.contributes) && m.contributes.every((c) => SLOT_TYPES.includes(c.type)),
       `${lang}: contributes 插槽合法`);
    ok(m.replaceable === true && m.minPluginApi === '1.0' &&
       typeof m.minVersion === 'string' && Array.isArray(m.revokedVersions),
       `${lang}: replaceable/minPluginApi/版本地板字段齐全`);

    let result;
    try { result = await runProcess(runtime, entry, dir); }
    catch (e) { ok(false, `${lang}: 生成的入口无法运行：${e.message}`); continue; }
    ok(result.code === 0, `${lang}: 生成入口正常退出`);
    const msgs = result.out.split('\n').map((s) => s.trim()).filter(Boolean).map((l) => JSON.parse(l));
    ok(msgs.find((x) => x.id === 1)?.result?.name === id, `${lang}: initialize 回包正确`);
    ok(msgs.find((x) => x.id === 2)?.result === 'pong', `${lang}: ping → pong`);
  }

  console.log('\n=== scaffold 拒绝不合规 id ===');
  for (const [label, id, lang] of [
    ['保留前缀 market.', 'market.evil', 'python'],
    ['保留前缀 kernel.', 'kernel.renderer', 'sh'],
    ['非法字符', 'bad id!', 'python'],
    ['未知语言', 'ok-id', 'rust'],
  ]) {
    const r = spawnSync(process.execPath, [script, lang, id, join(temp, 'should-not-exist')], { encoding: 'utf8' });
    ok(r.status !== 0, `拒绝 ${label}`);
  }
} finally {
  rmSync(temp, { recursive: true, force: true });
}

console.log(`\n结果：${pass} 通过 / ${fail} 失败`);
process.exit(fail === 0 ? 0 : 1);
