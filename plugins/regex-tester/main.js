#!/usr/bin/env node
// 用指定模式与 flags 测试文本，返回是否命中及全部匹配。 · MFP v1 外部插件，Node 标准库、stdio NDJSON、零依赖。
const readline = require('node:readline');

const CONTRIBUTES = [{"type": "tool", "name": "regex_test", "title": "正则测试", "schema": {"type": "object", "properties": {"pattern": {"type": "string", "description": "正则表达式"}, "flags": {"type": "string", "description": "g/i/m/s 等标志"}, "text": {"type": "string", "description": "被测文本"}}}}];

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
}

function runTool(name, args) {
  const pattern = args.pattern || '\\w+';
  const flags = (args.flags || 'g').replace(/[^gimsuy]/g, '');
  const text = args.text || args.who || '';
  let re, hits;
  try {
    re = new RegExp(pattern, flags);
    hits = re.global || re.sticky ? (text.match(re) || []) : [String((text.match(re) || [])[0] || '')];
  } catch (e) {
    return { content: [{ type: 'text', text: '正则错误: ' + e.message }] };
  }
  const out = 'matched=' + (hits.filter(Boolean).length > 0) +
    ' count=' + hits.filter(Boolean).length +
    ' hits=' + JSON.stringify(hits.slice(0, 20));
  return { content: [{ type: 'text', text: out }] };
}


const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { return; }
  const id = msg.id ?? 1;
  switch (msg.method) {
    case 'initialize':
      reply(id, { name: 'regex-tester', version: '1.0.0', contributes: CONTRIBUTES });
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
