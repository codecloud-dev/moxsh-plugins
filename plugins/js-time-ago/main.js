#!/usr/bin/env node
'use strict';
// MFP v1 外部插件（生成器产出）。纯 Node、stdio NDJSON、零 SDK。
const readline = require('readline');
const CONTRIBUTES = [{"type": "tool", "name": "js_time_ago", "title": "相对时间", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}];
function reply(id, result) {
  process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, result}) + '\n');
}
function compute(args) {
  const d = new Date(args.text || '');
  if (isNaN(d.getTime())) return '时间非法';
  const diff = Math.max(0, Date.now() - d.getTime());
  const m = Math.floor(diff / 60000);
  if (m < 1) return '刚刚';
  if (m < 60) return m + ' 分钟前';
  const h = Math.floor(m / 60);
  if (h < 24) return h + ' 小时前';
  return Math.floor(h / 24) + ' 天前';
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
  if (method === 'initialize') reply(id, { name: "\u76f8\u5bf9\u65f6\u95f4", version: "1.0.0", contributes: CONTRIBUTES });
  else if (method === 'ping') reply(id, 'pong');
  else if (method === 'tool/call' || method === 'invoke/slot') {
    const p = msg.params || {};
    reply(id, runTool(p.name, p.arguments || {}));
  }
  else if (method === 'shutdown' || method === 'disabled') rl.close();
});
