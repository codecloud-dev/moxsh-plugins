#!/usr/bin/env node
'use strict';
// MFP v1 外部插件（生成器产出）。纯 Node、stdio NDJSON、零 SDK。
const readline = require('readline');
const CONTRIBUTES = [{"type": "tool", "name": "js_template", "title": "字符串模板", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}];
function reply(id, result) {
  process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, result}) + '\n');
}
function compute(args) {
  const tpl = String(args.text || '');
  const vars = args.vars && typeof args.vars === 'object' ? args.vars : {};
  return tpl.replace(/\$\{(\w+)\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
}
function runTool(name, args) {
  const out = compute(args);
  return { content: [{ type: 'text', text: String(out) }] };
}
const rl = readline.createInterface({ input: process.stdin, terminal: false });
rl.on('line', (line) => {
  line = line.trim();
  if (!line) return;
  let msg;
  try { msg = JSON.parse(line); } catch (_) { return; }
  const method = msg.method, id = msg.id == null ? 1 : msg.id;
  if (method === 'initialize') reply(id, { name: "\u5b57\u7b26\u4e32\u6a21\u677f", version: "1.0.0", contributes: CONTRIBUTES });
  else if (method === 'ping') reply(id, 'pong');
  else if (method === 'tool/call' || method === 'invoke/slot') {
    const p = msg.params || {};
    reply(id, runTool(p.name, p.arguments || {}));
  }
  else if (method === 'shutdown' || method === 'disabled') rl.close();
});
