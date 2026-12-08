#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""统计文本的字符数、词数、行数与 UTF-8 字节数。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys


CONTRIBUTES = [{"type": "tool", "name": "text_stats", "title": "文本统计", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "待统计文本"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    text = args.get("text") or args.get("who") or ""
    words = len(text.split())
    lines = text.count("\n") + (1 if text else 0)
    chars = len(text)
    bytes_ = len(text.encode("utf-8"))
    out = "chars=%d words=%d lines=%d bytes=%d" % (chars, words, lines, bytes_)
    return {"content": [{"type": "text", "text": out}]}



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
        reply(_id, {"name": "text-stats", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
