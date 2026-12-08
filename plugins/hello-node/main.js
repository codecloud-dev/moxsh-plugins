#!/usr/bin/env node
// MFP v1 最小插件：Node.js 版，stdio NDJSON，无第三方依赖。
const readline = require('node:readline');

const CONTRIBUTES = [{
  type: 'tool',
  name: 'hello_node',
  title: 'Hello (Node)',
  schema: { type: 'object', properties: { who: { type: 'string' } } },
}];

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
}

rl.on('line', (line) => {
  let msg;
  try { msg = JSON.parse(line); } catch { return; }
  const id = msg.id ?? 1;
  switch (msg.method) {
    case 'initialize':
      reply(id, { name: 'hello-node', version: '1.0.0', contributes: CONTRIBUTES });
      break;
    case 'ping':
      reply(id, 'pong');
      break;
    case 'tool/call': {
      const params = msg.params || {};
      const args = params.arguments || {};
      const who = args.who || params.who || 'world';
      reply(id, { content: [{ type: 'text', text: `Hello, ${who}! (Node)` }] });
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
