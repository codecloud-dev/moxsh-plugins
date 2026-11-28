#!/usr/bin/env node
// 插件信任链工具（零依赖，Node 18+ 内置 crypto 的 ed25519）。
//
// 	self sign              # 生成自签 ed25519 密钥对（公钥内置进 App，私钥离线保存）
// 	node scripts/signing.mjs sign <包文件> <私钥.pem> <keyId> <发布者>
// 	node scripts/signing.mjs verify <包文件> <checksum值> <signature值> <公钥.pem>
// 	node scripts/signing.mjs check-catalog            # 校验 catalog.json 里 available 条目的完整性字段结构
//
// 设计：checksum 用 sha256(包字节)；signature = ed25519.sign(sha256 hex 字符串)。
// 私钥不入库；公钥嵌入 App 作为信任根。个人项目零成本，对齐 VS Code 的"签名清单"思路。

import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { generateKeyPairSync, createHash, sign, verify, createPrivateKey, createPublicKey } from 'node:crypto';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const [cmd, ...args] = process.argv.slice(2);

function sha256(buf) { return createHash('sha256').update(buf).digest('hex'); }

function keygen() {
  const { publicKey, privateKey } = generateKeyPairSync('ed25519');
  const pubPem = publicKey.export({ type: 'spki', format: 'pem' });
  const privPem = privateKey.export({ type: 'pkcs8', format: 'pem' });
  const outDir = join(root, 'keys');
  if (!existsSync(outDir)) mkdirSync(outDir, { recursive: true, mode: 0o700 });
  writeFileSync(join(outDir, 'mox-plugin-pub.pem'), pubPem, 'utf8');
  writeFileSync(join(outDir, 'mox-plugin-priv.pem'), privPem, { encoding: 'utf8', mode: 0o600 });
  console.log('✓ 生成密钥对：keys/mox-plugin-pub.pem（内置进 App）/ keys/mox-plugin-priv.pem（离线保存，切勿入库）');
  console.log('公钥指纹(sha256前16):', sha256(pubPem).slice(0, 16));
}

function signPkg() {
  const [pkgPath, privPath, keyId, publisher] = args;
  if (!pkgPath || !privPath || !keyId) {
    console.error('用法: sign <包文件> <私钥.pem> <keyId> [发布者]');
    process.exit(1);
  }
  const buf = readFileSync(pkgPath);
  const key = createPrivateKey(readFileSync(privPath));
  const checksum = sha256(buf);
  const sig = sign(null, Buffer.from(checksum, 'utf8'), key).toString('base64');
  const result = {
    file: pkgPath,
    checksum: { algo: 'sha256', value: checksum },
    signature: {
      algo: 'ed25519',
      value: sig,
      keyId,
      ...(publisher ? { certFingerprint: publisher } : {}),
      timestamp: new Date().toISOString(),
    },
  };
  const outPath = pkgPath + '.integrity.json';
  writeFileSync(outPath, JSON.stringify(result, null, 2) + '\n');
  console.log(`✓ 已签名 → ${outPath}`);
  console.log('  把 checksum / signature 两个对象填入 catalog.json 对应 entry 的 integrity 字段。');
}

function verifyPkg() {
  const [pkgPath, checksum, sigB64, pubPath] = args;
  if (!pkgPath || !checksum || !sigB64 || !pubPath) {
    console.error('用法: verify <包文件> <checksum> <signature(base64)> <公钥.pem>');
    process.exit(1);
  }
  const buf = readFileSync(pkgPath);
  const actual = sha256(buf);
  if (actual !== checksum) {
    console.error(`✗ checksum 不符：期望 ${checksum}，实际 ${actual}`);
    process.exit(1);
  }
  const key = createPublicKey(readFileSync(pubPath));
  const ok = verify(null, Buffer.from(checksum, 'utf8'), key, Buffer.from(sigB64, 'base64'));
  if (!ok) { console.error('✗ 签名验证失败'); process.exit(1); }
  console.log('✓ checksum 与 ed25519 签名均验证通过');
}

function checkCatalog() {
  const catalog = JSON.parse(readFileSync(join(root, 'catalog.json'), 'utf8'));
  let bad = 0;
  for (const e of catalog.entries) {
    const needsIntegrity = e.packageStatus === 'available' || e.packageStatus === 'yanked';
    if (!needsIntegrity) continue;
    const integ = e.integrity;
    if (!integ?.checksum?.value || !integ?.signature?.value || !e.signingKeyId) {
      console.error(`✗ ${e.id}: packageStatus=${e.packageStatus} 但缺 integrity/signingKeyId`);
      bad++;
      continue;
    }
    if (integ.signature.algo !== 'ed25519' && integ.signature.algo !== 'rsa-pss' && integ.signature.algo !== 'ecdsa') {
      console.error(`✗ ${e.id}: 非法签名算法 ${integ.signature.algo}`);
      bad++;
    }
  }
  if (bad) { console.error(`\n✗ catalog 完整性校验失败：${bad} 条不合规`); process.exit(1); }
  console.log(`✓ catalog 完整性校验通过（${catalog.entries.length} 条；current all planned → 无强制项）`);
}

switch (cmd) {
  case 'keygen': keygen(); break;
  case 'sign': signPkg(); break;
  case 'verify': verifyPkg(); break;
  case 'check-catalog': checkCatalog(); break;
  default:
    console.log('用法: signing.mjs <keygen|sign|verify|check-catalog> [参数...]');
}
