#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Base64 编码与解码，支持 URL-safe 变体。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys
import base64

CONTRIBUTES = [{"type": "tool", "name": "base64_codec", "title": "Base64 编解码", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "输入文本"}, "op": {"type": "string", "description": "encode / decode，默认 encode"}, "urlsafe": {"type": "boolean", "description": "是否用 URL-safe 变体"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    text = args.get("text") or args.get("who") or ""
    op = (args.get("op") or "encode").lower()
    urlsafe = bool(args.get("urlsafe"))
    enc = base64.urlsafe_b64encode if urlsafe else base64.b64encode
    dec = base64.urlsafe_b64decode if urlsafe else base64.b64decode
    try:
        out = enc(text.encode("utf-8")).decode("ascii") if op != "decode" \
            else dec(text.encode("ascii")).decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        out = "Base64 处理失败: %s" % exc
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
        reply(_id, {"name": "base64-util", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
