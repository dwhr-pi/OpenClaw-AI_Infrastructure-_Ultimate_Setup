#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/tools/helpers/simple_tool_common.sh"
rembg_python=''
for candidate in "${REMBG_PYTHON_BIN:-python3}" python3.12 python3.11 /opt/openclaw-python/python-3.11.17/bin/python3.11; do
  if "$candidate" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(not (3, 11) <= sys.version_info[:2] < (4, 0))' 2>/dev/null; then
    rembg_python="$(command -v "$candidate")"
    break
  fi
  [[ -z "${REMBG_PYTHON_BIN:-}" ]] || break
done
if [[ -z "$rembg_python" ]]; then
  echo 'Rembg benoetigt Python 3.11 bis unter 4.0 mit SSL und venv/ensurepip. REMBG_PYTHON_BIN setzen.' >&2
  exit 1
fi
venv=/opt/rembg/.venv
if [[ -L "$venv" || ( -e "$venv" && ! -x "$venv/bin/python" ) ]] ||
  { [[ -x "$venv/bin/python" ]] && ! "$venv/bin/python" -I -B -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] < (4, 0))'; }; then
  echo "Vorhandene Rembg-venv ist inkompatibel. Vor einem neuen Lauf separat sichern: $venv" >&2
  exit 1
fi
install_git_python_tool "Rembg" "https://github.com/danielgatis/rembg.git" "/opt/rembg" "" "$rembg_python"
