#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""mox.mcp-bridge — 把 MCP (Model Context Protocol) 工具桥接成 MFP v1 的 tool 插槽。

纯 Python 标准库、stdio NDJSON、零 SDK、零三方依赖。
宿主在 initialize 时可通过 params.mcpServers 注入 MCP server 清单：
    {"mcpServers": [{"name": "fs", "command": "npx", "args": ["-y", "server-fs"]}]}
也支持环境变量 MOX_MCP_SERVERS（同结构 JSON 数组）作为兜底。
本插件声明为 mox-labs（非 official）、可替换，禁用后由撤销栈回滚。
"""
import json
import os
import select
import subprocess
import sys
import time as _time

NAME = "mox.mcp-bridge"
VERSION = "1.0.0"
CONTRIBUTES = [{
    "type": "tool",
    "name": "mcp_bridge",
    "title": "MCP 工具桥接",
    "schema": {
        "type": "object",
        "properties": {
            "action": {"type": "string", "enum": ["describe", "list", "call"]},
            "server": {"type": "string"},
            "tool": {"type": "string"},
            "arguments": {"type": "object"},
            "spec": {"type": "object"},
        },
    },
}]

# 由 initialize 注入；此处仅作为未注入时的空默认值（绝不内置任何远端 server）。
SERVERS = []


def reply(msg_id, result):
    sys.stdout.write(json.dumps(
        {"jsonrpc": "2.0", "id": msg_id, "result": result},
        ensure_ascii=False) + "\n")
    sys.stdout.flush()


def text(s):
    return {"content": [{"type": "text", "text": s}]}


def load_servers(params):
    global SERVERS
    raw = params.get("mcpServers")
    if raw is None:
        env = os.environ.get("MOX_MCP_SERVERS")
        if env:
            try:
                raw = json.loads(env)
            except (ValueError, TypeError):
                raw = None
    if isinstance(raw, list):
        SERVERS = [s for s in raw if isinstance(s, dict) and isinstance(s.get("name"), str)]
    return SERVERS


def find_server(name):
    for s in SERVERS:
        if s.get("name") == name:
            return s
    return None


def read_response(proc, want_id, timeout=5.0):
    """从 MCP server 的 stdout 读到指定 id 的 JSON-RPC 响应（带超时）。"""
    deadline = _time.monotonic() + timeout
    while _time.monotonic() < deadline:
        ready, _, _ = select.select([proc.stdout], [], [], max(0, deadline - _time.monotonic()))
        if not ready:
            break
        line = proc.stdout.readline()
        if not line:
            break
        try:
            msg = json.loads(line)
        except (ValueError, TypeError):
            continue
        if msg.get("id") == want_id:
            return msg
    return None


def mcp_rpc(server, method, rpc_params, timeout=5.0):
    """对单个 MCP server 做一次 stdio JSON-RPC 往返，返回 result 或错误文本。"""
    cmd = server.get("command")
    if not isinstance(cmd, str) or not cmd:
        return "错误：server 未声明 command"
    args = server.get("args") or []
    if not isinstance(args, list):
        return "错误：server.args 必须是数组"
    env = dict(os.environ)
    extra = server.get("env")
    if isinstance(extra, dict):
        env.update({str(k): str(v) for k, v in extra.items()})
    proc = None
    try:
        proc = subprocess.Popen(
            [cmd] + [str(a) for a in args],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            env=env, shell=False,
        )
        proc.stdin.write(json.dumps({
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "mox-mcp-bridge", "version": VERSION},
            },
        }, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        if read_response(proc, 1, timeout) is None:
            return "错误：MCP initialize 超时或无响应"
        proc.stdin.write(json.dumps({
            "jsonrpc": "2.0", "method": "notifications/initialized",
        }, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        proc.stdin.write(json.dumps({
            "jsonrpc": "2.0", "id": 2, "method": method, "params": rpc_params,
        }, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        msg = read_response(proc, 2, timeout)
        if msg is None:
            return "错误：MCP %s 超时或无响应" % method
        if "error" in msg:
            return "MCP 错误：%s" % json.dumps(msg["error"], ensure_ascii=False)
        return msg.get("result", {})
    except (OSError, ValueError, TypeError) as exc:
        return "错误：启动/调用 MCP server 失败：%s" % exc
    finally:
        if proc is not None:
            try:
                proc.stdin.close()
            except OSError:
                pass
            proc.kill()
            try:
                proc.wait(timeout=1)
            except subprocess.TimeoutExpired:
                pass


def describe(spec):
    """把 MCP tools/list 的工具描述映射为 MFP tool 插槽声明。"""
    if not isinstance(spec, dict):
        return text("用法：action=describe, spec=<MCP tools/list 中的单个工具对象>")
    mfp_tool = {
        "type": "tool",
        "name": spec.get("name", "(unnamed)"),
        "title": spec.get("description") or spec.get("name", "(unnamed)"),
        "schema": spec.get("inputSchema") or {"type": "object", "properties": {}},
    }
    mapping = (
        "MCP → MFP 映射：\n"
        "  name         → contributes[].name\n"
        "  description  → contributes[].title\n"
        "  inputSchema  → contributes[].schema\n"
        "\n生成的 MFP 插槽声明：\n" +
        json.dumps(mfp_tool, ensure_ascii=False, indent=2)
    )
    return text(mapping)


def list_tools(server_name):
    if server_name:
        server = find_server(server_name)
        if not server:
            return text("未找到 MCP server：%s（已配置：%s）" % (
                server_name, ", ".join(s["name"] for s in SERVERS) or "无"))
        result = mcp_rpc(server, "tools/list", {})
        if isinstance(result, str):
            return text(result)
        tools = result.get("tools", []) if isinstance(result, dict) else []
        return text(json.dumps(tools, ensure_ascii=False, indent=2) or "(该 server 未声明工具)")
    lines = ["已注入的 MCP server（%d 个）：" % len(SERVERS)]
    lines += ["  - %s  command=%s" % (s["name"], s.get("command", "(未声明)")) for s in SERVERS]
    lines.append("\n用 action=list, server=<name> 拉取该 server 的工具清单。")
    return text("\n".join(lines))


def call_tool(server_name, tool_name, arguments):
    if not server_name or not tool_name:
        return text("用法：action=call, server=<name>, tool=<name>, arguments={...}")
    server = find_server(server_name)
    if not server:
        return text("未找到 MCP server：%s" % server_name)
    result = mcp_rpc(server, "tools/call", {
        "name": tool_name,
        "arguments": arguments if isinstance(arguments, dict) else {},
    })
    if isinstance(result, str):
        return text(result)
    # MCP tools/call 结果 {content:[{type,text}], isError} 与 MFP tool/call 同构，直接透传。
    if isinstance(result, dict) and isinstance(result.get("content"), list):
        return {"content": result["content"]}
    return text(json.dumps(result, ensure_ascii=False, indent=2))


def run_tool(params):
    args = params.get("arguments") or {}
    if not isinstance(args, dict):
        args = {}
    load_servers(params)  # 宿主每次 tool/call 都可能刷新注入的 server 清单
    action = args.get("action")
    if action == "describe":
        return describe(args.get("spec"))
    if action == "list":
        return list_tools(args.get("server"))
    if action == "call":
        return call_tool(args.get("server"), args.get("tool"), args.get("arguments"))
    # 默认（含守门脚本喂的 who 参数）：返回状态说明，不启动任何子进程。
    return text(
        "mox.mcp-bridge 已就绪。可用 action：describe（MCP→MFP 映射）/ "
        "list（枚举 server 或工具）/ call（调用 MCP 工具）。"
        "已注入 MCP server：%d 个。" % len(SERVERS)
    )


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
        load_servers((_msg.get("params") or {}))
        reply(_id, {"name": NAME, "version": VERSION, "contributes": CONTRIBUTES})
    elif _method == "ping":
        reply(_id, "pong")
    elif _method == "tool/call":
        reply(_id, run_tool(_msg.get("params") or {}))
    elif _method in ("shutdown", "disabled"):
        break
