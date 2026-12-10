#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MFP v1 外部插件（生成器产出）。纯标准库、stdio NDJSON、零 SDK。"""
import json
import sys

CONTRIBUTES = [{"type": "tool", "name": "json_diff_deep", "title": "JSON 深度对比", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]


def parse_json(text):
    return None, json.loads(text)


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def _compute(args):
    try:
        a = json.loads(args.get('a') or 'null')
        b = json.loads(args.get('b') or 'null')
        diffs = []
        def walk(x, y, p="$"):
            if type(x) != type(y):
                diffs.append("%s: 类型 %s -> %s" % (p, type(x).__name__, type(y).__name__)); return
            if isinstance(x, dict):
                for k in sorted(set(x) | set(y)):
                    if k not in x: diffs.append("%s.%s: 新增" % (p, k))
                    elif k not in y: diffs.append("%s.%s: 删除" % (p, k))
                    else: walk(x[k], y[k], p + "." + k)
            elif isinstance(x, list):
                if len(x) != len(y): diffs.append("%s: 长度 %d -> %d" % (p, len(x), len(y)))
                for i in range(min(len(x), len(y))): walk(x[i], y[i], "%s[%d]" % (p, i))
            elif x != y:
                diffs.append("%s: %r -> %r" % (p, x, y))
        walk(a, b)
        return "\n".join(diffs) if diffs else "无差异"
    except Exception as exc:
        return "对比失败: %s" % exc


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
        reply(_id, {"name": "JSON \u6df1\u5ea6\u5bf9\u6bd4", "version": "1.0.0", "contributes": CONTRIBUTES})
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
