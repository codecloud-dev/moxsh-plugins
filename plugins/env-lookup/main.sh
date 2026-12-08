#!/bin/sh
# 按名字读取一个环境变量的值，未设置时给出明确提示。 · MFP v1 外部插件，纯 POSIX sh、stdio NDJSON、零依赖。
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
      printf '{"jsonrpc":"2.0","id":%s,"result":%s}\n' "$id" '{"name": "env-lookup", "version": "1.0.0", "contributes": [{"type": "tool", "name": "env_lookup", "title": "环境变量查询", "schema": {"type": "object", "properties": {"name": {"type": "string", "description": "变量名"}}}}]}'
      ;;
    *'"method":"ping"'*|*'"method": "ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"tool/call"'*|*'"method": "tool/call"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      name=$(get_str "$line" name); [ -n "$name" ] || name=$(get_str "$line" who)
      # 用 printenv 而非 eval，避免变量名注入任意命令
      val=$(printenv "$name" 2>/dev/null) || val=
      if [ -z "$val" ]; then
        printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"%s 未设置或为空"}]}}\n' "$id" "$name"
      else
        printf '{"jsonrpc":"2.0","id":%s,"result":{"content":[{"type":"text","text":"%s=%s"}]}}\n' "$id" "$name" "$val"
      fi
      ;;
    *'"method":"shutdown"'*|*'"method": "shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
