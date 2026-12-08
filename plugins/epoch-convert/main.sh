#!/bin/sh
# 把 Unix 秒级时间戳转成可读 UTC 时间；无输入时用当前时间。 · MFP v1 外部插件，纯 POSIX sh、stdio NDJSON、零依赖。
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
      printf '{"jsonrpc":"2.0","id":%s,"result":%s}\n' "$id" '{"name": "epoch-convert", "version": "1.0.0", "contributes": [{"type": "tool", "name": "epoch_convert", "title": "时间戳转换", "schema": {"type": "object", "properties": {"epoch": {"type": "integer", "description": "秒级时间戳"}}}}]}'
      ;;
    *'"method":"ping"'*|*'"method": "ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"tool/call"'*|*'"method": "tool/call"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      epoch=$(printf '%s\n' "$line" | sed -n 's/.*"epoch"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1)
      [ -n "$epoch" ] || epoch=$(date +%s)
      human=$(date -u -d "@$epoch" '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || date -u -r "$epoch" '+%Y-%m-%dT%H:%M:%SZ' 2>/dev/null || echo unknown)
      printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"%s -> %s"}]}}\n' "$id" "$epoch" "$human"
      ;;
    *'"method":"shutdown"'*|*'"method": "shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
