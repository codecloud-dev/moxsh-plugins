#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""插件市场单一真源生成器。

一份 PLUGINS 定义同时产出：
  - plugins/<id>/plugin.json（v2 MFP 清单）
  - plugins/<id>/main.py|main.js|main.sh（可执行入口）
  - plugins/<id>/README.md
  - catalog.json / plugins.json 对应条目（字段零漂移）

用法：python3 scripts/gen_plugins.py
幂等：重复运行字节级一致；不覆盖手工改动以外的未知插件目录。
"""
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO_VERSION = "1.4.0.0100"
UPDATED = "2026-12-20"
AUTHOR = "codecloud-dev"
REPOSITORY = "codecloud-dev/moxsh-plugins"
MIN_APP = "0.7.0"
MIN_API = "1.0"

# 每个插件：id, name, desc, runtime, tool_name, tool_title, tags, body(Py/JS/SH 实现片段)
# body 是 run_tool(args) 的函数体（Python），或 JS 的 switch 分支体，或 SH 的 case 体。
PY_PLUGINS = [
    ("json-min", "JSON 压缩", "把 JSON 压成单行最小表示（去多余空白）。",
     "json_min", "JSON 压缩", ["utility", "json", "python"], """
try:
    out = json.dumps(json.loads(args.get('text') or ''), ensure_ascii=False, separators=(',', ':'))
except Exception as exc:
    out = "JSON 压缩失败: %s" % exc
return out
"""),
    ("json-keys", "JSON 键路径", "列出 JSON 对象/数组中的全部键路径。",
     "json_keys", "JSON 键路径", ["utility", "json", "python"], """
def walk(node, prefix="$"):
    paths = []
    if isinstance(node, dict):
        for k, v in node.items():
            paths.append(prefix + "." + str(k))
            paths.extend(walk(v, prefix + "." + str(k)))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            paths.extend(walk(v, prefix + "[%d]" % i))
    return paths
try:
    _, data = parse_json(args.get('text') or '')
    out = "\\n".join(walk(data)) or "(无键)"
except Exception as exc:
    out = "解析失败: %s" % exc
return out
"""),
    ("json-validate", "JSON 校验器", "校验 JSON 合法性并回报位置/行列。",
     "json_validate", "JSON 校验", ["utility", "json", "python"], """
text = args.get('text') or ''
try:
    json.loads(text)
    out = "OK: 合法 JSON（%d 字节）" % len(text)
except Exception as exc:
    out = "INVALID: %s" % exc
return out
"""),
    ("text-reverse", "文本反转", "按字符反转文本（支持 Unicode）。",
     "text_reverse", "文本反转", ["utility", "text", "python"], """
return (args.get('text') or '')[::-1]
"""),
    ("text-trim", "文本清理", "去首尾空白、归一化 CRLF、折叠连续空行。",
     "text_trim", "文本清理", ["utility", "text", "python"], """
s = (args.get('text') or '').replace('\\r\\n', '\\n').replace('\\r', '\\n')
lines = [ln.rstrip() for ln in s.split('\\n')]
out = "\\n".join(lines).strip()
while '\\n\\n\\n' in out:
    out = out.replace('\\n\\n\\n', '\\n\\n')
return out
"""),
    ("text-case", "中英文大小写", "英文大小写转换（upper/lower/title/swap）。",
     "text_case", "大小写转换", ["utility", "text", "python"], """
s = args.get('text') or ''
mode = args.get('mode') or 'upper'
return {'upper': str.upper, 'lower': str.lower, 'title': str.title, 'swap': str.swapcase}.get(mode, str.upper)(s)
"""),
    ("word-count", "字数统计", "统计字数/词数/行数/字节数（UTF-8）。",
     "word_count", "字数统计", ["utility", "text", "python"], """
s = args.get('text') or ''
chars = len(s)
words = len(s.split())
lines = s.count('\\n') + (1 if s and not s.endswith('\\n') else 0)
return "字符 %d · 词 %d · 行 %d · 字节 %d" % (chars, words, lines, len(s.encode('utf-8')))
"""),
    ("hash-sha512", "SHA-512 摘要", "计算文本的 SHA-512 十六进制摘要。",
     "hash_sha512", "SHA-512", ["utility", "crypto", "python"], """
import hashlib
return hashlib.sha512((args.get('text') or '').encode('utf-8')).hexdigest()
"""),
    ("hash-md5", "MD5 摘要", "计算文本的 MD5（仅用于非安全校验场景）。",
     "hash_md5", "MD5", ["utility", "crypto", "python"], """
import hashlib
return hashlib.md5((args.get('text') or '').encode('utf-8')).hexdigest()
"""),
    ("base64-decode", "Base64 解码", "解码 Base64（含 URL-safe），非法输入给可读错误。",
     "base64_decode", "Base64 解码", ["utility", "encoding", "python"], """
import base64
s = args.get('text') or ''
try:
    pad = s + '=' * (-len(s) % 4)
    return base64.b64decode(pad.replace('-', '+').replace('_', '/')).decode('utf-8', 'replace')
except Exception as exc:
    return "解码失败: %s" % exc
"""),
    ("url-encode", "URL 编码", "对文本做百分号编码 / 解码。",
     "url_encode", "URL 编码", ["utility", "web", "python"], """
import urllib.parse
s = args.get('text') or ''
return urllib.parse.quote(s, safe='') if args.get('mode') != 'decode' else urllib.parse.unquote(s)
"""),
    ("regex-find", "正则提取", "用正则在文本中查找全部匹配（Python re）。",
     "regex_find", "正则提取", ["utility", "regex", "python"], """
import re
pattern = args.get('pattern') or ''
text = args.get('text') or ''
try:
    found = [m.group(0) for m in re.finditer(pattern, text)]
    return "\\n".join(found) if found else "(无匹配)"
except Exception as exc:
    return "正则错误: %s" % exc
"""),
    ("csv-json", "CSV→JSON", "把简单 CSV 文本转成 JSON 数组。",
     "csv_json", "CSV 转 JSON", ["utility", "data", "python"], """
import csv, io
text = args.get('text') or ''
try:
    rows = list(csv.DictReader(io.StringIO(text)))
    return json.dumps(rows, ensure_ascii=False, indent=2)
except Exception as exc:
    return "CSV 解析失败: %s" % exc
"""),
    ("num-base", "进制转换", "整数在 2/8/10/16 进制间互转。",
     "num_base", "进制转换", ["utility", "math", "python"], """
raw = (args.get('text') or '').strip()
to = int(args.get('to') or 16)
try:
    n = int(raw, 0)
    return {2: bin, 8: oct, 10: str, 16: hex}.get(to, hex)(n)
except Exception as exc:
    return "转换失败: %s" % exc
"""),
    ("uuid-validate", "UUID 校验", "校验并规范化 UUID（v1-v5）。",
     "uuid_validate", "UUID 校验", ["utility", "encoding", "python"], """
import uuid
s = (args.get('text') or '').strip()
try:
    u = uuid.UUID(s)
    return "%s (version %d)" % (str(u), u.version)
except Exception as exc:
    return "非法 UUID: %s" % exc
"""),
    ("json-diff-deep", "JSON 深度对比", "递归对比两个 JSON 的键与值差异（含类型）。",
     "json_diff_deep", "JSON 深度对比", ["utility", "json", "python"], """
try:
    a = json.loads(args.get('a') or 'null')
    b = json.loads(args.get('b') or 'null')
    diffs = []
    def walk(x, y, p="$"):
        if type(x) != type(y):
            diffs.append("%s: 类型 %s -> %s" % (p, type(x).__name__, type(y).__name__)); return
        if isinstance(x, dict):
            for k in sorted(set(x) | set(y)):
                if k not in x: diffs.append("%s.%s: 新增" % (p, k))
                elif k not in y: diffs.append("%s.%s: 删除" % (p, k))
                else: walk(x[k], y[k], p + "." + k)
        elif isinstance(x, list):
            if len(x) != len(y): diffs.append("%s: 长度 %d -> %d" % (p, len(x), len(y)))
            for i in range(min(len(x), len(y))): walk(x[i], y[i], "%s[%d]" % (p, i))
        elif x != y:
            diffs.append("%s: %r -> %r" % (p, x, y))
    walk(a, b)
    return "\\n".join(diffs) if diffs else "无差异"
except Exception as exc:
    return "对比失败: %s" % exc
"""),
    ("text-indent", "文本缩进", "给多行文本统一加/减缩进。",
     "text_indent", "文本缩进", ["utility", "text", "python"], """
s = args.get('text') or ''
n = max(0, min(int(args.get('n') or 2), 16))
prefix = ' ' * n
return "\\n".join(prefix + ln for ln in s.split('\\n'))
"""),
    ("time-format", "时间格式化", "把 epoch 秒转成 ISO-8601 UTC 时间。",
     "time_format", "时间格式化", ["utility", "time", "python"], """
from datetime import datetime, timezone
try:
    v = float(args.get('text') or 0)
    return datetime.fromtimestamp(v, timezone.utc).isoformat()
except Exception as exc:
    return "时间解析失败: %s" % exc
"""),
    ("random-pick", "随机抽取", "从逗号分隔的候选项中随机抽取 n 个。",
     "random_pick", "随机抽取", ["utility", "random", "python"], """
import random
items = [x.strip() for x in (args.get('text') or '').split(',') if x.strip()]
if not items: return "(无候选项)"
try: n = max(1, min(int(args.get('n') or 1), len(items)))
except ValueError: n = 1
return ", ".join(random.sample(items, n))
"""),
    ("mfp-profile-lint", "Profile 校验", "校验 MFP profile JSON：bundle/patch 顺序与禁止替换市场锚。",
     "mfp_profile_lint", "Profile 校验", ["mfp", "profile", "python"], """
try:
    obj = json.loads(args.get('text') or '{}')
except Exception as exc:
    return "非法 profile JSON: %s" % exc
if not isinstance(obj, dict):
    return "profile 必须是对象"
layers = obj.get('layers') or []
if not isinstance(layers, list):
    return "layers 必须是数组"
issues = []
for i, layer in enumerate(layers):
    if not isinstance(layer, dict) or not layer.get('id'):
        issues.append("layers[%d] 缺 id" % i)
        continue
    if layer.get('id', '').startswith('market.official') and layer.get('op') == 'replace':
        issues.append("layers[%d] 试图替换市场信任锚" % i)
return "\\n".join(issues) if issues else "OK: %d 层 profile 合法" % len(layers)
"""),
    ("mfp-bundle-plan", "Bundle 叠加计划", "把 bundle/patch 列表排成 dsh 式叠加顺序并标记可逆性。",
     "mfp_bundle_plan", "Bundle 计划", ["mfp", "bundle", "python"], """
try:
    obj = json.loads(args.get('text') or '{}')
except Exception as exc:
    return "非法 bundle JSON: %s" % exc
bundles = obj.get('bundles') or []
if not isinstance(bundles, list):
    return "bundles 必须是数组"
lines = []
for i, b in enumerate(bundles):
    bid = b.get('id', '?') if isinstance(b, dict) else '?'
    op = b.get('op', 'apply') if isinstance(b, dict) else 'apply'
    lines.append("%d. %s [%s] -> undo:%d" % (i + 1, bid, op, len(bundles) - i))
return "\\n".join(lines) or "(无 bundle)"
"""),
    ("mfp-slot-diff", "插槽差异", "对比两份 slot owner JSON，列出新增/删除/替换（含恢复提示）。",
     "mfp_slot_diff", "插槽差异", ["mfp", "slot", "python"], """
try:
    before = json.loads(args.get('a') or '{}')
    after = json.loads(args.get('b') or '{}')
except Exception as exc:
    return "非法 slot JSON: %s" % exc
rows = []
for key in sorted(set(before) | set(after)):
    old = before.get(key, '(无)')
    new = after.get(key, '(无)')
    if old != new:
        rows.append("%s: %s -> %s" % (key, old, new))
return "\\n".join(rows) or "无插槽变化"
"""),
    ("mfp-manifest-check", "MFP 清单体检", "检查插件清单必备字段与唯一信任锚规则（离线纯标准库）。",
     "mfp_manifest_check", "清单体检", ["mfp", "manifest", "python"], """
try:
    obj = json.loads(args.get('text') or '{}')
except Exception as exc:
    return "非法清单 JSON: %s" % exc
issues = []
required = ['schemaVersion', 'id', 'version', 'runtime', 'entry', 'contributes']
for k in required:
    if k not in obj:
        issues.append("缺字段: %s" % k)
pid = str(obj.get('id') or '')
if pid.startswith('market.official.') or pid == 'market.official.evil':
    issues.append("不得伪装市场信任锚")
for c in obj.get('contributes') or []:
    if isinstance(c, dict) and 'replace' in c:
        target = str(c['replace'])
        if 'market.official' in target:
            issues.append("不得替换市场信任锚: %s" % target)
return "\\n".join(issues) if issues else "OK: 清单结构合法"
"""),
]

JS_PLUGINS = [
    ("js-string-template", "字符串模板", "按 ${key} 占位符填充 JSON 变量（Node）。",
     "js_template", "字符串模板", ["utility", "text", "node"], """
const tpl = String(args.text || '');
const vars = args.vars && typeof args.vars === 'object' ? args.vars : {};
return tpl.replace(/\\$\\{(\\w+)\\}/g, (m, k) => (k in vars ? String(vars[k]) : m));
"""),
    ("js-url-query", "URL 查询解析", "解析 query string 为对象（Node）。",
     "js_url_query", "查询解析", ["utility", "web", "node"], """
const s = String(args.text || '').replace(/^\\?/, '');
const out = {};
for (const part of s.split('&')) {
  if (!part) continue;
  const i = part.indexOf('=');
  const k = decodeURIComponent(i < 0 ? part : part.slice(0, i));
  const v = i < 0 ? '' : decodeURIComponent(part.slice(i + 1));
  out[k] = v;
}
return JSON.stringify(out, null, 2);
"""),
    ("js-json-path", "JSON 取值", "按点号路径取 JSON 内值（Node）。",
     "js_json_path", "JSON 取值", ["utility", "json", "node"], """
let cur;
try { cur = JSON.parse(args.text || 'null'); } catch (e) { return 'JSON 解析失败: ' + e.message; }
const path = String(args.path || '').split('.').filter(Boolean);
for (const k of path) {
  if (cur == null || !(k in cur)) return '路径不存在: ' + k;
  cur = cur[k];
}
return typeof cur === 'object' ? JSON.stringify(cur, null, 2) : String(cur);
"""),
    ("js-time-ago", "相对时间", "把 ISO 时间转成「n 分钟前」中文相对时间（Node）。",
     "js_time_ago", "相对时间", ["utility", "time", "node"], """
const d = new Date(args.text || '');
if (isNaN(d.getTime())) return '时间非法';
const diff = Math.max(0, Date.now() - d.getTime());
const m = Math.floor(diff / 60000);
if (m < 1) return '刚刚';
if (m < 60) return m + ' 分钟前';
const h = Math.floor(m / 60);
if (h < 24) return h + ' 小时前';
return Math.floor(h / 24) + ' 天前';
"""),
]

SH_PLUGINS = [
    ("sh-lines", "行首编号", "给每行文本加行号（POSIX sh）。",
     "sh_lines", "行首编号", ["utility", "text", "shell"], """
i=1
printf '%s\\n' "$_mfp_text" | while IFS= read -r line; do
  printf '%4d  %s\\n' "$i" "$line"
  i=$((i + 1))
done
"""),
    ("sh-which", "命令探测", "检查一组命令是否在 PATH 中（POSIX sh）。",
     "sh_which", "命令探测", ["utility", "sys", "shell"], """
for c in $_mfp_text; do
  if command -v "$c" >/dev/null 2>&1; then
    printf '✓ %s -> %s\\n' "$c" "$(command -v "$c")"
  else
    printf '✗ %s 未找到\\n' "$c"
  fi
done
"""),
    ("sh-env-filter", "环境变量过滤", "按前缀列出环境变量（POSIX sh，无 eval）。",
     "sh_env_filter", "环境变量过滤", ["utility", "sys", "shell"], """
prefix="${_mfp_text:-}"
env | LC_ALL=C sort | while IFS= read -r line; do
  case "$line" in "$prefix"*) printf '%s\\n' "$line";; esac
done
"""),
]

# 官方功能替换插件：直接 replace 官方 bundle 的插槽，证明「官方功能也能被替换」。
# 注意：id 不使用 market./kernel.（唯一保留前缀仅 market.），replace 目标是官方 bundle slot key。
REPLACE_PLUGINS = [
    ("alt-clear", "增强清屏", "替换官方 command:clear：清屏并打印时间戳横幅。",
     "command", "command:clear", "enhanced_clear", "增强清屏", "python3", "main.py",
     ["replacement", "replaces-official", "command"], """
from datetime import datetime, timezone
return "\\x1b[2J\\x1b[H" + "─" * 40 + "\\n" + \\
    "  MFP 插件接管清屏 · " + datetime.now(timezone.utc).isoformat() + "\\n" + "─" * 40
"""),
    ("alt-theme", "暗夜主题", "替换官方 theme:glass：深色高对比主题描述。",
     "theme", "theme:glass", "midnight_theme", "暗夜主题", "python3", "main.py",
     ["replacement", "replaces-official", "theme"], """
return "theme:midnight bg=#0B1020 fg=#E6EDF3 accent=#58A6FF radius=12 blur=18"
"""),
    ("alt-renderer", "轻量渲染器", "替换官方 renderer:cpu：声明一个轻量渲染器 provider。",
     "renderer", "renderer:cpu", "lite_renderer", "轻量渲染器", "python3", "main.py",
     ["replacement", "replaces-official", "renderer"], """
return "renderer:lite profile=low-latency glyph-cache=on sixel=auto"
"""),
    ("alt-session", "远程会话后端", "替换官方 session-backend:ssh：声明自定义会话 transport。",
     "session-backend", "session-backend:ssh", "remote_session", "远程会话后端", "python3", "main.py",
     ["replacement", "replaces-official", "session"], """
return "session-backend:remote transport=websocket keepalive=30s reconnect=on"
"""),
    ("alt-inference", "自定义推理后端", "替换官方 inference-backend:llama-cpp：声明外部推理 provider。",
     "inference-backend", "inference-backend:llama-cpp", "custom_infer", "自定义推理后端", "python3", "main.py",
     ["replacement", "replaces-official", "ai"], """
return "inference-backend:custom endpoint=local://mfp-infer ctx=8192 quant=q4"
"""),
    ("alt-statusbar", "极简状态栏", "替换官方 ui:statusbar：自定义状态栏区块。",
     "ui", "ui:statusbar", "mini_statusbar", "极简状态栏", "python3", "main.py",
     ["replacement", "replaces-official", "ui"], """
return "ui:statusbar left=cwd right=clock height=24 opacity=0.8"
"""),
    ("alt-input", "离线输入法", "替换官方 command:input：追加本地词库提示，不联网。",
     "command", "command:input", "offline_ime", "离线输入法", "python3", "main.py",
     ["replacement", "replaces-official", "input"], """
return "input:shell ime=local dict=zh-en punctuation=smart network=off"
"""),
    ("alt-market-ui", "极简市场首页", "替换官方 ui:marketplace：只展示已签名与可回滚插件。",
     "ui", "ui:marketplace", "lean_market", "极简市场首页", "python3", "main.py",
     ["replacement", "replaces-official", "market"], """
return "ui:marketplace filter=signed-only sort=updated rollback=on trust-anchor=market.official"
"""),
]


def parse_json(text):
    return None, json.loads(text)


def py_entry(name, version, contributes, body, tool_name):
    return f'''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = {json.dumps(contributes, ensure_ascii=False)}


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({{"jsonrpc": "2.0", "id": msg_id, "result": result}}, ensure_ascii=False) + "\\n")
    sys.stdout.flush()


def _compute(args):
{_indent(body.strip(), 4)}


def run_tool(name, args):
    out = _compute(args)
    return {{"content": [{{"type": "text", "text": str(out)}}]}}


for _raw in sys.stdin:
    _raw = _raw.strip()
    if not _raw:
        continue
    try:
        _msg = json.loads(_raw)
    except (ValueError, TypeError):
        continue
    _method = _msg.get("method")
    _id = _msg.get("id", 1)
    if _method == "initialize":
        reply(_id, {{"name": {json.dumps(name)}, "version": {json.dumps(version)}, "contributes": CONTRIBUTES}})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {{}}
        reply(_id, run_tool(_p.get("name"), _p.get("arguments") or {{}}))
    elif _method == "invoke/slot":
        _p = _msg.get("params") or {{}}
        reply(_id, run_tool(_p.get("name"), _p.get("arguments") or {{}}))
    elif _method in ("shutdown", "disabled"):
        break
'''


def js_entry(name, version, contributes, body):
    return f'''#!/usr/bin/env node
'use strict';
// MFP v1 外部插件（生成器产出）。纯 Node、stdio NDJSON、零 SDK。
const readline = require('readline');
const CONTRIBUTES = {json.dumps(contributes, ensure_ascii=False)};
function reply(id, result) {{
  process.stdout.write(JSON.stringify({{jsonrpc: '2.0', id, result}}) + '\\n');
}}
function compute(args) {{
{_indent(body.strip(), 2)}
}}
function runTool(name, args) {{
  const out = compute(args);
  return {{ content: [{{ type: 'text', text: String(out) }}] }};
}}
const rl = readline.createInterface({{ input: process.stdin, terminal: false }});
rl.on('line', (line) => {{
  line = line.trim();
  if (!line) return;
  let msg;
  try {{ msg = JSON.parse(line); }} catch (_) {{ return; }}
  const method = msg.method, id = msg.id == null ? 1 : msg.id;
  if (method === 'initialize') reply(id, {{ name: {json.dumps(name)}, version: {json.dumps(version)}, contributes: CONTRIBUTES }});
  else if (method === 'ping') reply(id, 'pong');
  else if (method === 'tool/call' || method === 'invoke/slot') {{
    const p = msg.params || {{}};
    reply(id, runTool(p.name, p.arguments || {{}}));
  }}
  else if (method === 'shutdown' || method === 'disabled') rl.close();
}});
'''


def sh_entry(name, version, contributes, body, tool_name):
    # 纯 POSIX sh 的 MFP 插件：initialize 回 {name,version,contributes}，
    # tool/call 用 sed 抽取 arguments.text/who 并跑 body，把输出作为 content.text 回传。
    con_json = json.dumps(contributes, ensure_ascii=False)
    init_json = json.dumps({"name": name, "version": version, "contributes": contributes}, ensure_ascii=False)
    return f'''#!/bin/sh
# MFP v1 外部插件（生成器产出）。纯 POSIX sh、stdio NDJSON、零 SDK。
INIT='{init_json}'
CONTRIBUTES='{con_json}'
reply() {{
  printf '{{"jsonrpc":"2.0","id":%s,"result":%s}}\\n' "$1" "$2"
}}
json_escape() {{
  printf '%s' "$1" | sed -e 's/\\\\/\\\\\\\\/g' -e 's/"/\\\\"/g' -e 's/\\t/\\\\t/g'
}}
mid_of() {{
  m=$(printf '%s' "$1" | sed -n 's/.*"id":\\([0-9]*\\).*/\\1/p')
  [ -z "$m" ] && m=1
  printf '%s' "$m"
}}
arg_text() {{
  # 从 NDJSON 里抽 arguments.text，其次 arguments.who；避免 eval。
  t=$(printf '%s' "$1" | sed -n 's/.*"text"[[:space:]]*:[[:space:]]*"\\([^"]*\\)".*/\\1/p')
  [ -z "$t" ] && t=$(printf '%s' "$1" | sed -n 's/.*"who"[[:space:]]*:[[:space:]]*"\\([^"]*\\)".*/\\1/p')
  printf '%s' "$t"
}}
while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize'*)
      reply "$(mid_of "$line")" "$INIT"
      ;;
    *'"method":"ping'*)
      reply "$(mid_of "$line")" '"pong"'
      ;;
    *'"method":"tool/call'*)
      _mfp_text=$(arg_text "$line")
      _out=$({_indent(body.strip(), 6)})
      _esc=$(json_escape "$_out")
      reply "$(mid_of "$line")" "{{\\"content\\":[{{\\"type\\":\\"text\\",\\"text\\":\\"$_esc\\"}}]}}"
      ;;
    *'"method":"shutdown'*|*'"method":"disabled'*)
      break
      ;;
  esac
done
'''


def _indent(text, n):
    pad = ' ' * n
    return '\n'.join(pad + ln if ln.strip() else ln for ln in text.split('\n'))


def make_entry(pid, name, desc, runtime, entry, contributes, tags, replaceable=True):
    return {
        "id": pid, "name": name, "version": "1.0.0", "minVersion": "1.0.0",
        "revokedVersions": [], "author": AUTHOR, "description": desc, "type": "plugin",
        "minAppVersion": MIN_APP, "permissions": [], "price": 0.0, "purchased": False,
        "sizeBytes": 0, "tags": tags, "repository": REPOSITORY, "path": "plugins/" + pid,
        "packageStatus": "planned", "runtime": runtime, "entry": entry,
        "contributes": contributes, "replaceable": replaceable, "minPluginApi": MIN_API,
    }


def main():
    cat = json.loads((ROOT / "catalog.json").read_text())
    plugs = json.loads((ROOT / "plugins.json").read_text())
    existing = {e["id"] for e in cat["entries"]}

    new_entries = []

    # 普通工具插件
    for pid, name, desc, tool, title, tags, body in PY_PLUGINS:
        con = [{"type": "tool", "name": tool, "title": title,
                "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]
        _write_plugin(pid, name, py_entry(name, "1.0.0", con, body, tool), con,
                      "python3", "main.py", desc, tags)
        new_entries.append(make_entry(pid, name, desc, "python3", "main.py", con, tags))

    for pid, name, desc, tool, title, tags, body in JS_PLUGINS:
        con = [{"type": "tool", "name": tool, "title": title,
                "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]
        _write_plugin(pid, name, js_entry(name, "1.0.0", con, body), con,
                      "node", "main.js", desc, tags)
        new_entries.append(make_entry(pid, name, desc, "node", "main.js", con, tags))

    for pid, name, desc, tool, title, tags, body in SH_PLUGINS:
        con = [{"type": "tool", "name": tool, "title": title,
                "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]
        _write_plugin(pid, name, sh_entry(name, "1.0.0", con, body, tool), con,
                      "sh", "main.sh", desc, tags)
        new_entries.append(make_entry(pid, name, desc, "sh", "main.sh", con, tags))

    # 官方功能替换插件
    for pid, name, desc, ctype, target, tool, title, runtime, entry, tags, body in REPLACE_PLUGINS:
        con = [{"type": ctype, "name": tool, "title": title, "replace": target,
                "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]
        _write_plugin(pid, name, py_entry(name, "1.0.0", con, body, tool), con,
                      runtime, entry, desc, tags)
        new_entries.append(make_entry(pid, name, desc, runtime, entry, con, tags))

    # 已存在的 id 必须整体刷新，否则修正生成器后旧字段会残留在索引里，
    # 造成 plugin.json 与 catalog/plugins.json 漂移（守门脚本会抓到）。
    for e in new_entries:
        replaced_in_cat = False
        for i, old in enumerate(cat["entries"]):
            if old["id"] == e["id"]:
                cat["entries"][i] = e
                replaced_in_cat = True
                break
        if not replaced_in_cat:
            cat["entries"].append(e)

        replaced_in_plugs = False
        for i, old in enumerate(plugs["plugins"]):
            if old["id"] == e["id"]:
                plugs["plugins"][i] = e
                replaced_in_plugs = True
                break
        if not replaced_in_plugs:
            plugs["plugins"].append(e)

        existing.add(e["id"])

    cat["repoVersion"] = plugs["repoVersion"] = REPO_VERSION
    cat["updated"] = plugs["updated"] = UPDATED
    (ROOT / "catalog.json").write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n")
    (ROOT / "plugins.json").write_text(json.dumps(plugs, ensure_ascii=False, indent=2) + "\n")
    print(f"生成完成：新增 {len(new_entries)} 个插件，目录共 {len(cat['entries'])} 个")


def _write_plugin(pid, name, code, con, runtime, entry, desc, tags):
    d = ROOT / "plugins" / pid
    d.mkdir(parents=True, exist_ok=True)
    (d / entry).write_text(code)
    (d / entry).chmod(0o755)
    manifest = {
        "schemaVersion": "2.0", "id": pid, "name": name, "version": "1.0.0",
        "minVersion": "1.0.0", "revokedVersions": [],
        "type": "plugin", "runtime": runtime, "entry": entry, "contributes": con,
        "replaceable": True, "permissions": [], "minPluginApi": MIN_API,
        "description": desc, "author": AUTHOR, "tags": tags,
    }
    (d / "plugin.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    kinds = ", ".join(c["type"] for c in con)
    repl = ""
    for c in con:
        if "replace" in c:
            repl = f"\n\n> **替换官方功能**：本插件声明 `replace: \"{c['replace']}\"`，"
            repl += "启用后接管该官方默认插槽；禁用后由撤销栈自动恢复官方实现。这是 dsh 式「官方功能也能被替换」的真实例子。"
    (d / "README.md").write_text(
        f"# {name}\n\n{desc}\n\n- 清单版本：MFP v2（`schemaVersion: 2.0`）\n"
        f"- 运行时：`{runtime}` · 入口：`{entry}`\n- 贡献插槽：`{kinds}`{repl}\n\n"
        f"## 自测\n\n```sh\nprintf '%s\\n' "
        f"'{{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{{}}}}' "
        f"'{{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"ping\"}}' "
        f"'{{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"shutdown\"}}' | ./{entry}\n```\n"
    )


if __name__ == "__main__":
    main()
