#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = [{"type": "tool", "name": "mfp_bundle_plan", "title": "Bundle 计划", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _compute(args):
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
    return "\n".join(lines) or "(无 bundle)"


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
        reply(_id, {"name": "Bundle \u53e0\u52a0\u8ba1\u5212", "version": "1.0.0", "contributes": CONTRIBUTES})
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
