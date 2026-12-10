#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = [{"type": "tool", "name": "text_case", "title": "大小写转换", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _compute(args):
    s = args.get('text') or ''
    mode = args.get('mode') or 'upper'
    return {'upper': str.upper, 'lower': str.lower, 'title': str.title, 'swap': str.swapcase}.get(mode, str.upper)(s)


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
        reply(_id, {"name": "\u4e2d\u82f1\u6587\u5927\u5c0f\u5199", "version": "1.0.0", "contributes": CONTRIBUTES})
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
