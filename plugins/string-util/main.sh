#!/bin/sh
# 返回输入字符串的字符长度（POSIX 参数展开实现）。 · MFP v1 外部插件，纯 POSIX sh、stdio NDJSON、零依赖。
get_id() {
  printf '%s\n' "$1" | sed -n 's/.*"id"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1
}
# 从一行 JSON 里取字符串字段：$1=整行 $2=字段名
get_str() {
  _f="$2"
  printf '%s\n' "$1" | sed -n 's/.*"'${_f}'"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' | head -n 1
}

while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*|*'"method": "initialize"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":%s}\n' "$id" '{"name": "string-util", "version": "1.0.0", "contributes": [{"type": "tool", "name": "string_len", "title": "字符串长度", "schema": {"type": "object", "properties": {"text": {"type": "string", "description": "输入字符串"}}}}]}'
      ;;
    *'"method":"ping"'*|*'"method": "ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"tool/call"'*|*'"method": "tool/call"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      text=$(get_str "$line" text); [ -n "$text" ] || text=$(get_str "$line" who)
      len=${#text}
      printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"length=%s"}]}}\n' "$id" "$len"
      ;;
    *'"method":"shutdown"'*|*'"method": "shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
