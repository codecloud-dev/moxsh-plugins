#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""拆解 URL 的 scheme / host / port / path / query / fragment。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys
from urllib.parse import urlsplit, parse_qsl

CONTRIBUTES = [{"type": "tool", "name": "url_parse", "title": "URL 解析", "schema": {"type": "object", "properties": {"url": {"type": "string", "description": "待解析 URL"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    url = args.get("url") or args.get("who") or ""
    parts = urlsplit(url)
    query = parse_qsl(parts.query, keep_blank_values=True)
    lines = [
        "scheme  = %s" % parts.scheme,
        "netloc  = %s" % parts.netloc,
        "host    = %s" % (parts.hostname or ""),
        "port    = %s" % (parts.port if parts.port is not None else ""),
        "path    = %s" % parts.path,
        "query   = %s" % json.dumps(query, ensure_ascii=False),
        "fragment= %s" % parts.fragment,
    ]
    return {"content": [{"type": "text", "text": "\n".join(lines)}]}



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
        reply(_id, {"name": "url-parse", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
