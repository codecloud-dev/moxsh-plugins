#!/usr/bin/env python3
"""MFP v1 最小插件：只需 stdio NDJSON，无 SDK 依赖。"""
import json
import sys

CONTRIBUTES = [{
    "type": "tool",
    "name": "hello_python",
    "title": "Hello (Python)",
    "schema": {
        "type": "object",
        "properties": {"who": {"type": "string", "description": "要问候的名字"}},
    },
}]


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result},
        ensure_ascii=False,
    ) + "\n")
    sys.stdout.flush()


for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        continue
    try:
        msg = json.loads(raw)
    except (ValueError, TypeError):
        continue  # 非法行只记日志（stderr），不参与协议
    method = msg.get("method")
    msg_id = msg.get("id", 1)

    if method == "initialize":
        reply(msg_id, {
            "name": "hello-python",
            "version": "1.0.0",
            "contributes": CONTRIBUTES,
        })
    elif method == "ping":
        reply(msg_id, "pong")
    elif method == "tool/call":
        args = (msg.get("params") or {}).get("arguments") or {}
        who = args.get("who") or (msg.get("params") or {}).get("who") or "world"
        reply(msg_id, {"content": [{"type": "text", "text": f"Hello, {who}! (Python)"}]})
    elif method in ("shutdown", "disabled"):
        break
    # enabled 等通知无需回包
