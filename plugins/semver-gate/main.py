#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""严格 semver 比较闸门。MFP v1 外部插件，纯标准库、stdio NDJSON。"""
import json
import re
import sys

NAME = "semver-gate"
VERSION = "1.0.0"
CONTRIBUTES = [{"type": "tool", "name": "semver_gate", "title": "语义版本闸门", "schema": {"type": "object", "properties": {"candidate": {"type": "string"}, "minimum": {"type": "string"}}}}]
SEMVER_RE = re.compile(r"^(\d+)\.(\d+)\.(\d+)(?:-([0-9A-Za-z.-]+))?(?:\+[0-9A-Za-z.-]+)?$")


def reply(msg_id, result):
    sys.stdout.write(json.dumps({"jsonrpc": "2.0", "id": msg_id, "result": result}, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def parse(value):
    match = SEMVER_RE.match(value or "")
    if not match:
        raise ValueError(f"非法 semver: {value}")
    major, minor, patch, pre = match.groups()
    nums = (int(major), int(minor), int(patch))
    # 发布版本 > 任何预发布版本；预发布按标识字典序比较。
    rank = (1,) if pre is None else (0, pre)
    return nums, rank


def compare(a, b):
    (an, ar), (bn, br) = parse(a), parse(b)
    if an != bn:
        return (an > bn) - (an < bn)
    if ar != br:
        return (ar > br) - (ar < br)
    return 0


def run_tool(params):
    args = params.get("arguments") or {}
    candidate = args.get("candidate") or args.get("who") or ""
    minimum = args.get("minimum") or "0.0.0"
    try:
        delta = compare(candidate, minimum)
    except ValueError as exc:
        return {"content": [{"type": "text", "text": f"拒绝：{exc}"}]}
    decision = "ALLOW" if delta >= 0 else "BELOW_MIN"
    return {"content": [{"type": "text", "text": f"{decision} candidate={candidate} minimum={minimum}"}]}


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
