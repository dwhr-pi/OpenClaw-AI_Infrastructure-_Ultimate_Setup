#!/usr/bin/env bash
# No mutable vendor script, status adoption, download or service start.
set -Eeuo pipefail
ROOT="$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
if [[ "$#" -eq 1 && "$1" == --install-native ]]; then
  exec python3 -I -B "$ROOT/scripts/security/core_native_install.py" ollama
fi
if [[ "$#" -eq 2 && "$1" == --install-native && "$2" == --experimental-ubuntu-2204 ]]; then
  exec python3 -I -B "$ROOT/scripts/security/core_native_install.py" ollama "$2"
fi
HELPER="$ROOT/scripts/security/core_source_gate.py"
[[ -f "$HELPER" && ! -L "$HELPER" ]] || {
  printf 'Ollama: Quellenpruefung fehlt; nichts geaendert.\n' >&2
  exit 1
}
exec python3 -I -B "$HELPER" ollama "$@"
