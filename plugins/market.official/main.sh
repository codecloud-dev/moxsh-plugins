#!/bin/sh
# 官方市场信任锚的最小实现，内置于内核引导层。
# 本文件仅为清单/包格式示例：保留 id 前缀 market.，replaceable=false。
# 运行时对覆盖/替换/卸载该插槽的请求一律回 ERR_RESERVED_SLOT。

get_id() {
  printf '%s\n' "$1" | sed -n 's/.*"id"[[:space:]]*:[[:space:]]*\([0-9][0-9]*\).*/\1/p' | head -n 1
}

while IFS= read -r line; do
  case "$line" in
    *'"method":"initialize"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":{"name":"market.official","version":"1.0.0","contributes":[{"type":"provider","name":"market.official","title":"官方插件市场"}]}}\n' "$id"
      ;;
    *'"method":"ping"'*)
      id=$(get_id "$line"); [ -n "$id" ] || id=1
      printf '{"jsonrpc":"2.0","id":%s,"result":"pong"}\n' "$id"
      ;;
    *'"method":"shutdown"'*|*'"method":"disabled"'*)
      break
      ;;
  esac
done
