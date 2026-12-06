#!/usr/bin/env bash

require_linux_go() {
  local required_minor="$1" tool="${2:-}" version helper binary
  if [[ -n "${OPENCLAW_GO_BIN_DIR:-}" ]]; then
    if [[ "$OPENCLAW_GO_BIN_DIR" != /* || ! -x "$OPENCLAW_GO_BIN_DIR/go" ]]; then
      echo 'OPENCLAW_GO_BIN_DIR muss das absolute bin-Verzeichnis einer Linux-Go-Installation sein.' >&2
      return 1
    fi
    export PATH="$OPENCLAW_GO_BIN_DIR:$PATH"
  fi
  export GOTOOLCHAIN=local GOENV=off GOWORK=off GOTELEMETRY=off
  version="$(go version 2>/dev/null || true)"
  if [[ "$version" =~ ^go[[:space:]]version[[:space:]]go([0-9]+)\.([0-9]+)(\.[0-9]+)?[[:space:]]linux/ ]] &&
    ((BASH_REMATCH[1] > 1 || (BASH_REMATCH[1] == 1 && BASH_REMATCH[2] >= required_minor))); then
    return 0
  fi
  if [[ -n "$tool" && -z "${OPENCLAW_GO_BIN_DIR:-}" ]]; then
    helper="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/legacy_go_bootstrap.py"
    binary="$(python3 -B "$helper" "$tool")" || return 1
    export PATH="${binary%/*}:$PATH"
    require_linux_go "$required_minor"
    return
  fi
  echo "Linux-Go >=1.$required_minor erforderlich; gefunden: ${version:-kein Go}. OPENCLAW_GO_BIN_DIR auf dessen bin-Verzeichnis setzen." >&2
  return 1
}
