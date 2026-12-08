#!/usr/bin/env node
// MFP v1 语言无关性实证：真起 catalog 里每个 v2 外部插件的子进程，
// 喂 initialize / ping / tool/call / enabled / shutdown 的 NDJSON，
// 断言回包符合协议 §1/§2/§3。运行：node scripts/check-examples.mjs
//
// 这是对「Python/JS/Shell/Go 都能写插件」的可执行证明，不是贴代码片段。
import { spawn } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const SLOT_TYPES = ['tool','skill','command','ui','theme','keybinding','session-backend','inference-backend','renderer','provider'];
const readJson = (p) => JSON.parse(readFileSync(join(root, p), 'utf8'));
const catalog = readJson('catalog.json');
const targets = (catalog.entries ?? [])
  .filter((e) => typeof e.entry === 'string')
  .map((e) => ({ ...e, manifest: readJson(join(e.path, 'plugin.json')) }));

let pass = 0, fail = 0;
const ok = (cond, msg) => {
  if (cond) { pass++; console.log('  ✓ ' + msg); }
  else { fail++; console.error('  ✗ ' + msg); }
};

function run(entry) {
  return new Promise((resolve, reject) => {
    const child = spawn(entry.runtime, [entry.entry], {
      cwd: join(root, entry.path),
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    let out = '', err = '', done = false;
    child.stdout.setEncoding('utf8');
    child.stderr.setEncoding('utf8');
    child.stdout.on('data', (d) => { out += d; });
    child.stderr.on('data', (d) => { err += d; });
    const timer = setTimeout(() => {
      if (done) return;
      done = true;
      child.kill('SIGKILL');
      reject(new Error('插件 5s 内未退出（握手/关闭超时）'));
    }, 5000);
    child.on('error', (e) => {
      if (done) return;
      done = true; clearTimeout(timer); reject(e);
    });
    child.on('close', (code) => {
      if (done) return;
      done = true; clearTimeout(timer); resolve({ code, out, err });
    });

    const send = (o) => child.stdin.write(JSON.stringify(o) + '\n');
    send({ jsonrpc: '2.0', id: 1, method: 'initialize', params: {
      hostInfo: { name: 'moxsh-gate', version: '1.1.0' },
      capabilities: [], grantedPermissions: [],
    } });
    send({ jsonrpc: '2.0', id: 2, method: 'ping', params: {} });
    const tool = (entry.contributes ?? []).find((c) => c.type === 'tool');
    if (tool) {
      send({ jsonrpc: '2.0', id: 3, method: 'tool/call', params: {
        name: tool.name, arguments: { who: 'MFP' },
      } });
    }
    send({ jsonrpc: '2.0', method: 'enabled' }); // 通知，无 id
    send({ jsonrpc: '2.0', id: 99, method: 'shutdown', params: {} });
    child.stdin.end();
  });
}

console.log('=== MFP v1 多语言外部插件进程实测 ===');
ok(targets.length >= 3, `catalog 至少有 3 个 v2 外部插件（实际 ${targets.length}）`);

for (const entry of targets) {
  console.log(`\n=== ${entry.id} [runtime=${entry.runtime} entry=${entry.entry}] ===`);
  let result;
  try {
    result = await run(entry);
  } catch (e) {
    ok(false, `进程启动/退出异常：${e.message}`);
    continue;
  }
  ok(result.code === 0, `进程正常退出（code=${result.code}）`);
  if (result.err.trim()) console.log(`      [stderr] ${result.err.trim().split('\n')[0]}`);

  let msgs;
  try {
    msgs = result.out.split('\n').map((s) => s.trim()).filter(Boolean).map((l) => JSON.parse(l));
    ok(true, `stdout 全部是合法 NDJSON（${msgs.length} 行）`);
  } catch (e) {
    ok(false, `stdout 出现非 JSON 行：${e.message}`);
    continue;
  }
  ok(msgs.every((m) => m.jsonrpc === '2.0' && typeof m.id === 'number' && 'result' in m),
     '每行符合 JSON-RPC 2.0 响应子集');

  const init = msgs.find((m) => m.id === 1);
  ok(!!init && typeof init.result?.name === 'string' && typeof init.result?.version === 'string',
     'initialize 回 {name, version, contributes}');
  ok(Array.isArray(init?.result?.contributes) &&
     init.result.contributes.every((c) => c && SLOT_TYPES.includes(c.type)),
     'initialize.contributes 插槽类型合法');
  ok(JSON.stringify(init?.result?.contributes ?? null) === JSON.stringify(entry.manifest.contributes ?? null),
     'initialize.contributes 与 plugin.json 一致');

  ok(msgs.find((m) => m.id === 2)?.result === 'pong', 'ping → "pong"');
  const tool = (entry.contributes ?? []).find((c) => c.type === 'tool');
  if (tool) {
    const call = msgs.find((m) => m.id === 3);
    ok(Array.isArray(call?.result?.content) && typeof call.result.content[0]?.text === 'string',
       'tool/call 可调用并返回 content');
  }
  ok(!msgs.some((m) => m.error), '未返回 error');
  ok(!msgs.some((m) => m.id === 99), 'shutdown 按协议直接退出（无回包）');
}

console.log(`\n结果：${pass} 通过 / ${fail} 失败`);
process.exit(fail === 0 ? 0 : 1);
