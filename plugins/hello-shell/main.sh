#!/bin/sh
# MFP v1 最小插件：纯 POSIX sh，零依赖，stdio NDJSON。
# 注意：stderr 只写日志；协议消息一律走 stdout，且必须单行 + \n 结尾。

get_id() {
  printf '%s\n' "$1" | sed -n 's/.*"id"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1
}

while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*|*'"method": "initialize"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":{"name":"hello-shell","version":"1.0.0","contributes":[{"type":"command","name":"hello-shell","title":"Hello (Shell)"}]}}\n' "$id"
      ;;
    *'"method":"ping"'*|*'"method": "ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"shutdown"'*|*'"method": "shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
    # enabled 等通知无需回包
  esac
done
