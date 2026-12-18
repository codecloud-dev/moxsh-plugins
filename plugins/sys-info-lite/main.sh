#!/bin/sh
# MFP v1 纯 POSIX sh 插件：输出内核名与 UTC 时间，零依赖、stdio NDJSON。
# 协议消息走 stdout；stderr 只用于诊断。

get_id() {
  printf '%s\n' "$1" | sed -n 's/.*"id"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1
}

CONTRIB='[{"type":"command","name":"sys_info_lite","title":"轻量系统信息","schema":{"type":"object","properties":{}}}]'

while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*|*'"method": "initialize"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":{"name":"sys-info-lite","version":"1.0.0","contributes":%s}}\n' "$id" "$CONTRIB"
      ;;
    *'"method":"ping"'*|*'"method": "ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"tool/call"'*|*'"method": "tool/call"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      kernel=$(uname -s 2>/dev/null || echo unknown)
      now=$(date -u +%Y-%m-%dT%H:%M:%SZ 2>/dev/null || echo unknown)
      text="kernel=$kernel utc=$now"
      # 用 Python 做 JSON 字符串转义会引入依赖；这里字段均为安全 ASCII。
      printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"%s"}]}}\n' "$id" "$text"
      ;;
    *'"method":"shutdown"'*|*'"method": "shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
