#!/usr/bin/env node
'use strict';
// MFP v1 外部插件（生成器产出）。纯 Node、stdio NDJSON、零 SDK。
const readline = require('readline');
const CONTRIBUTES = [{"type": "tool", "name": "js_url_query", "title": "查询解析", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}];
function reply(id, result) {
  process.stdout.write(JSON.stringify({jsonrpc: '2.0', id, result}) + '\n');
}
function compute(args) {
  const s = String(args.text || '').replace(/^\?/, '');
  const out = {};
  for (const part of s.split('&')) {
    if (!part) continue;
    const i = part.indexOf('=');
    const k = decodeURIComponent(i < 0 ? part : part.slice(0, i));
    const v = i < 0 ? '' : decodeURIComponent(part.slice(i + 1));
    out[k] = v;
  }
  return JSON.stringify(out, null, 2);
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
  if (method === 'initialize') reply(id, { name: "URL \u67e5\u8be2\u89e3\u6790", version: "1.0.0", contributes: CONTRIBUTES });
  else if (method === 'ping') reply(id, 'pong');
  else if (method === 'tool/call' || method === 'invoke/slot') {
    const p = msg.params || {};
    reply(id, runTool(p.name, p.arguments || {}));
  }
  else if (method === 'shutdown' || method === 'disabled') rl.close();
});
