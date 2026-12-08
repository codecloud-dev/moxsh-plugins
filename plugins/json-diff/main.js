#!/usr/bin/env node
// 对比两段 JSON 的顶层键，列出新增、删除与类型变化。 · MFP v1 外部插件，Node 标准库、stdio NDJSON、零依赖。
const readline = require('node:readline');

const CONTRIBUTES = [{"type": "tool", "name": "json_diff", "title": "JSON 键差异", "schema": {"type": "object", "properties": {"a": {"type": "string", "description": "基准 JSON"}, "b": {"type": "string", "description": "目标 JSON"}}}}];

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
}

function runTool(name, args) {
  const parse = (s) => JSON.parse(s || '{}');
  let a, b;
  try { a = parse(args.a); b = parse(args.b || args.who); }
  catch (e) { return { content: [{ type: 'text', text: 'JSON 错误: ' + e.message }] }; }
  const ka = Object.keys(a || {}), kb = Object.keys(b || {});
  const added = kb.filter(k => !ka.includes(k));
  const removed = ka.filter(k => !kb.includes(k));
  const changed = ka.filter(k => kb.includes(k) &&
    typeof a[k] !== typeof b[k]);
  const out = 'added=' + JSON.stringify(added) +
    ' removed=' + JSON.stringify(removed) +
    ' typeChanged=' + JSON.stringify(changed);
  return { content: [{ type: 'text', text: out }] };
}


const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { return; }
  const id = msg.id ?? 1;
  switch (msg.method) {
    case 'initialize':
      reply(id, { name: 'json-diff', version: '1.0.0', contributes: CONTRIBUTES });
      break;
    case 'ping':
      reply(id, 'pong');
      break;
    case 'tool/call': {
      const params = msg.params || {};
      reply(id, runTool(params.name, params.arguments || {}));
      break;
    }
    case 'shutdown':
    case 'disabled':
      rl.close();
      break;
    // enabled 等通知无需回包
  }
});
rl.on('close', () => process.exit(0));
