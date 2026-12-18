#!/usr/bin/env node
// MFP v1 外部插件：审计插槽是否违反唯一信任锚规则。stdio NDJSON，零依赖。
const readline = require('node:readline');

const NAME = 'mfp-slot-audit';
const VERSION = '1.0.0';
const CONTRIBUTES = [{
  type: 'tool',
  name: 'mfp_slot_audit',
  title: 'MFP 插槽审计',
  schema: { type: 'object', properties: { text: { type: 'string' } } },
}];

function reply(id, result) {
  process.stdout.write(JSON.stringify({ jsonrpc: '2.0', id, result }) + '\n');
}

function audit(params) {
  const args = (params && params.arguments) || {};
  const raw = args.text || args.who || 'market.official,session-backend:x11,kernel.renderer';
  const slots = String(raw).split(',').map((s) => s.trim()).filter(Boolean);
  const lines = slots.map((slot) => {
    const reserved = slot === 'market.official' || slot.startsWith('market.');
    return `${slot} -> ${reserved ? 'TRUST_ANCHOR (不可替换)' : 'REPLACEABLE (可替换)'}`;
  });
  lines.push(`kernel.* 可替换=${slots.some((s) => s.startsWith('kernel.')) ? '是' : '未检测'}`);
  return { content: [{ type: 'text', text: lines.join('\n') }] };
}

const rl = readline.createInterface({ input: process.stdin, crlfDelay: Infinity });
rl.on('line', (line) => {
  const raw = line.trim();
  if (!raw) return;
  let msg;
  try { msg = JSON.parse(raw); } catch { return; }
  const id = typeof msg.id === 'number' ? msg.id : 1;
  switch (msg.method) {
    case 'initialize':
      reply(id, { name: NAME, version: VERSION, contributes: CONTRIBUTES });
      break;
    case 'ping':
      reply(id, 'pong');
      break;
    case 'tool/call':
      reply(id, audit(msg.params || {}));
      break;
    case 'shutdown':
    case 'disabled':
      rl.close();
      break;
    default:
      break;
  }
});
rl.on('close', () => process.exit(0));
