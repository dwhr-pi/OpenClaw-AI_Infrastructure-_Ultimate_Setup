#!/usr/bin/env bash

require_linux_node() {
  local need_npm="${1:-0}" npm_path
  if [[ -n "${OPENCLAW_NODE_BIN_DIR:-}" ]]; then
    if [[ "$OPENCLAW_NODE_BIN_DIR" != /* || ! -x "$OPENCLAW_NODE_BIN_DIR/node" ]]; then
      echo 'OPENCLAW_NODE_BIN_DIR muss das absolute bin-Verzeichnis einer Linux-Node-Installation sein.' >&2
      return 1
    fi
    export PATH="$OPENCLAW_NODE_BIN_DIR:$PATH"
  fi
  if ! node -e 'process.exit(process.platform === "linux" && Number(process.versions.node.split(".")[0]) >= 22 ? 0 : 1)' 2>/dev/null; then
    echo 'Linux-Node.js ab Version 22 erforderlich. OPENCLAW_NODE_BIN_DIR auf dessen bin-Verzeichnis setzen.' >&2
    return 1
  fi
  if [[ "$need_npm" == 1 ]]; then
    npm_path="$(command -v npm)" || npm_path=''
    if [[ -z "$npm_path" || ( -n "${OPENCLAW_NODE_BIN_DIR:-}" && "$npm_path" != "$OPENCLAW_NODE_BIN_DIR/npm" ) ]] ||
      ! node "$npm_path" --version >/dev/null 2>&1; then
      echo 'Passendes Linux-npm erforderlich. OPENCLAW_NODE_BIN_DIR auf die Linux-Installation mit Node und npm setzen.' >&2
      return 1
    fi
  fi
}
