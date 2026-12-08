#!/usr/bin/env node
// 在 camelCase / snake_case / kebab-case / UPPER / lower 之间转换标识符。 · MFP v1 外部插件，Node 标准库、stdio NDJSON、零依赖。
const readline = require('node:readline');

const CONTRIBUTES = [{"type": "tool", "name": "case_convert", "title": "命名风格转换", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "输入标识符"}, "style": {"type": "string", "description": "camel/snake/kebab/upper/lower"}}}}];

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
}

function runTool(name, args) {
  const src = String(args.text || args.who || '');
  const style = String(args.style || 'snake').toLowerCase();
  const words = src.replace(/([a-z0-9])([A-Z])/g, '$1 $2')
    .split(/[^A-Za-z0-9]+/).filter(Boolean);
  let out;
  switch (style) {
    case 'camel':
      out = words.map((w, i) => i === 0 ? w.toLowerCase()
        : w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join('');
      break;
    case 'kebab': out = words.map(w => w.toLowerCase()).join('-'); break;
    case 'upper': out = src.toUpperCase(); break;
    case 'lower': out = src.toLowerCase(); break;
    default: out = words.map(w => w.toLowerCase()).join('_');
  }
  return { content: [{ type: 'text', text: out }] };
}


const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { return; }
  const id = msg.id ?? 1;
  switch (msg.method) {
    case 'initialize':
      reply(id, { name: 'case-convert', version: '1.0.0', contributes: CONTRIBUTES });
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
