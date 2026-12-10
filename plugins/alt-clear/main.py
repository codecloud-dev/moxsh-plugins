#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = [{"type": "command", "name": "enhanced_clear", "title": "增强清屏", "replace": "command:clear", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _compute(args):
    from datetime import datetime, timezone
    return "\x1b[2J\x1b[H" + "─" * 40 + "\n" + \
        "  MFP 插件接管清屏 · " + datetime.now(timezone.utc).isoformat() + "\n" + "─" * 40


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
        reply(_id, {"name": "\u589e\u5f3a\u6e05\u5c4f", "version": "1.0.0", "contributes": CONTRIBUTES})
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
