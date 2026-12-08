#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""批量生成 RFC 4122 v4 UUID，一行一个。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys
import uuid

CONTRIBUTES = [{"type": "tool", "name": "uuid_gen", "title": "生成 UUID", "schema": {"type": "object", "properties": {"count": {"type": "integer", "description": "生成数量，1-100，默认 1"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    raw = args.get("count", args.get("who", 1))
    try:
        count = int(raw)
    except (TypeError, ValueError):
        count = 1
    count = max(1, min(count, 100))
    out = "\n".join(str(uuid.uuid4()) for _ in range(count))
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
        reply(_id, {"name": "uuid-gen", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
