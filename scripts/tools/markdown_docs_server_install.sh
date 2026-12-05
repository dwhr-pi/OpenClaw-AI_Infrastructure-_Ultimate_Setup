#!/usr/bin/env bash
# Native GitHub sources only; installing never starts the server.
set -euo pipefail
ROOT="$(cd "${BASH_SOURCE[0]%/*}/../.." && pwd)"
if [[ "$#" == 1 && "$1" == --interactive ]]; then
  if ! { : </dev/tty >/dev/tty; } 2>/dev/null; then
    echo 'Markdown-Docs-Server: gefuehrte Einrichtung braucht ein Terminal. Im Terminal --interactive verwenden oder den CLI-Plan lesen.' >&2
    exit 3
  fi
  exec bash "$ROOT/scripts/markdown_docs_server_menu.sh" --action install
fi
APPLY=false
for ARG in "$@"; do
  if [[ "$ARG" == "--apply" ]]; then APPLY=true; fi
done
if [[ "$APPLY" == false ]]; then
  "${GAP_TOOLS_PYTHON_BIN:-python3}" -I -B "$ROOT/scripts/documentation_server/lifecycle.py" install "$@"
  printf '%s\n' 'Nur Plan, NICHT installiert: --source-commit SHA und --apply erforderlich. Gefuehrte Einrichtung: --interactive oder Optionen -> 22.' >&2
  exit 2
fi
exec "${GAP_TOOLS_PYTHON_BIN:-python3}" -I -B "$ROOT/scripts/documentation_server/lifecycle.py" install "$@"
