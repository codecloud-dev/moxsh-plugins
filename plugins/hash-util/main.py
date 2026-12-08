#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""计算文本的 SHA-256 / SHA-1 / MD5 摘要，导出可校验的十六进制。 · MFP v1 外部插件，纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys
import hashlib

CONTRIBUTES = [{"type": "tool", "name": "hash_text", "title": "哈希计算", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "待计算文本"}, "algo": {"type": "string", "description": "sha256 / sha1 / md5，默认 sha256"}}}}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def run_tool(name, args):
    text = args.get("text") or args.get("who") or ""
    algo = (args.get("algo") or "sha256").lower()
    if algo not in ("sha256", "sha1", "md5"):
        algo = "sha256"
    digest = hashlib.new(algo, text.encode("utf-8")).hexdigest()
    return {"content": [{"type": "text", "text": "%s(%s) = %s" % (algo, text, digest)}]}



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
        reply(_id, {"name": "hash-util", "version": "1.0.0", "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        _p = _msg.get("params") or {}
        _args = _p.get("arguments") or {}
        reply(_id, run_tool(_p.get("name"), _args))
    elif _method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
