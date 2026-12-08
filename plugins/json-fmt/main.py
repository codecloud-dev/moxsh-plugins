#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""JSON 美化与校验工具：把一段 JSON 按缩进重排，非法输入返回可读错误。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys


CONTRIBUTES = [{"type": "tool", "name": "json_fmt", "title": "JSON 格式化", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "待格式化的 JSON 文本"}, "indent": {"type": "integer", "description": "缩进空格数，默认 2"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    text = args.get("text") or args.get("who") or ""
    try:
        indent = int(args.get("indent", 2))
    except (TypeError, ValueError):
        indent = 2
    indent = max(0, min(indent, 8))
    try:
        parsed = json.loads(text)
        out = json.dumps(parsed, ensure_ascii=False, indent=indent)
    except Exception as exc:  # noqa: BLE001 - 工具层把错误作为文本回传
        out = "JSON 解析失败: %s" % exc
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
        reply(_id, {"name": "json-fmt", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
