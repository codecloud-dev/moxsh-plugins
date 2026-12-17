#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = [{"type": "tool", "name": "mfp_manifest_check", "title": "清单体检", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _compute(args):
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
    return "\n".join(issues) if issues else "OK: 清单结构合法"


def run_tool(name, args):
    out = _compute(args)
    return {"content": [{"type": "text", "text": str(out)}]}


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
        reply(_id, {"name": "MFP \u6e05\u5355\u4f53\u68c0", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        reply(_id, run_tool(_p.get("name"), _p.get("arguments") or {}))
    elif _method == "invoke/slot":
        _p = _msg.get("params") or {}
        reply(_id, run_tool(_p.get("name"), _p.get("arguments") or {}))
    elif _method in ("shutdown", "disabled"):
        break
