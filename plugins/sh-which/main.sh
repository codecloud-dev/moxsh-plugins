#!/bin/sh
# MFP v1 外部插件（生成器产出）。纯 POSIX sh、stdio NDJSON、零 SDK。
INIT='{"name": "命令探测", "version": "1.0.0", "contributes": [{"type": "tool", "name": "sh_which", "title": "命令探测", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]}'
CONTRIBUTES='[{"type": "tool", "name": "sh_which", "title": "命令探测", "schema": {"type": "object", "properties": {"text": {"type": "string"}}}}]'
reply() {
  printf '{"jsonrpc":"2.0","id":%s,"result":%s}\n' "$1" "$2"
}
json_escape() {
  printf '%s' "$1" | sed -e 's/\\/\\\\/g' -e 's/"/\\"/g' -e 's/\t/\\t/g'
}
mid_of() {
  m=$(printf '%s' "$1" | sed -n 's/.*"id":\([0-9]*\).*/\1/p')
  [ -z "$m" ] && m=1
  printf '%s' "$m"
}
arg_text() {
  # 从 NDJSON 里抽 arguments.text，其次 arguments.who；避免 eval。
  t=$(printf '%s' "$1" | sed -n 's/.*"text"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  [ -z "$t" ] && t=$(printf '%s' "$1" | sed -n 's/.*"who"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p')
  printf '%s' "$t"
}
while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize'*)
      reply "$(mid_of "$line")" "$INIT"
      ;;
    *'"method":"ping'*)
      reply "$(mid_of "$line")" '"pong"'
      ;;
    *'"method":"tool/call'*)
      _mfp_text=$(arg_text "$line")
      _out=$(      for c in $_mfp_text; do
        if command -v "$c" >/dev/null 2>&1; then
          printf '✓ %s -> %s\n' "$c" "$(command -v "$c")"
        else
          printf '✗ %s 未找到\n' "$c"
        fi
      done)
      _esc=$(json_escape "$_out")
      reply "$(mid_of "$line")" "{\"content\":[{\"type\":\"text\",\"text\":\"$_esc\"}]}"
      ;;
    *'"method":"shutdown'*|*'"method":"disabled'*)
      break
      ;;
  esac
done
