#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""嵌套 JSON → 点号键路径。MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

NAME = "json-flatten"
VERSION = "1.0.0"
CONTRIBUTES = [{"type": "tool", "name": "json_flatten", "title": "JSON 扁平化", "schema": {"type": "object", "properties": {"text": {"type": "string"}, "separator": {"type": "string"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def flatten(value, prefix, sep, out):
    if isinstance(value, dict):
        for k, v in value.items():
            path = f"{prefix}{sep}{k}" if prefix else str(k)
            flatten(v, path, sep, out)
    elif isinstance(value, list):
        for i, v in enumerate(value):
            flatten(v, f"{prefix}{sep}{i}" if prefix else str(i), sep, out)
    else:
        out[prefix or "value"] = value


def run_tool(params):
    args = params.get("arguments") or {}
    sep = args.get("separator") or "."
    text = args.get("text") or args.get("who") or "{}"
    try:
        value = json.loads(text)
    except (ValueError, TypeError) as exc:
        return {"content": [{"type": "text", "text": f"JSON 解析失败：{exc}"}]}
    out = {}
    flatten(value, "", sep, out)
    lines = [f"{k}={json.dumps(v, ensure_ascii=False)}" for k, v in sorted(out.items())]
    return {"content": [{"type": "text", "text": "\n".join(lines) or "(empty)"}]}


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
        reply(_id, {"name": NAME, "version": VERSION, "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        reply(_id, run_tool(_msg.get("params") or {}))
    elif _method in ("shutdown", "disabled"):
        break
