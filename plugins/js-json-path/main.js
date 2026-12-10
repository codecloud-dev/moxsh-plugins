#!/usr/bin/env node
'use strict';
// MFP v1 外部插件（生成器产出）。纯 Node、stdio NDJSON、零 SDK。
const readline = require('readline');
const CONTRIBUTES = [{"type": "tool", "name": "js_json_path", "title": "JSON 取值", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}];
function reply(id, result) {
  process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, result}) + '\n');
}
function compute(args) {
  let cur;
  try { cur = JSON.parse(args.text || 'null'); } catch (e) { return 'JSON 解析失败: ' + e.message; }
  const path = String(args.path || '').split('.').filter(Boolean);
  for (const k of path) {
    if (cur == null || !(k in cur)) return '路径不存在: ' + k;
    cur = cur[k];
  }
  return typeof cur === 'object' ? JSON.stringify(cur, null, 2) : String(cur);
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
  if (method === 'initialize') reply(id, { name: "JSON \u53d6\u503c", version: "1.0.0", contributes: CONTRIBUTES });
  else if (method === 'ping') reply(id, 'pong');
  else if (method === 'tool/call' || method === 'invoke/slot') {
    const p = msg.params || {};
    reply(id, runTool(p.name, p.arguments || {}));
  }
  else if (method === 'shutdown' || method === 'disabled') rl.close();
});
