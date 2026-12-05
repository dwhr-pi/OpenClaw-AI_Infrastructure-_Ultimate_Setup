#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/tools/helpers/simple_tool_common.sh"
unstructured_python=''
for candidate in "${UNSTRUCTURED_PYTHON_BIN:-python3}" python3.12 python3.11 /opt/openclaw-python/python-3.11.17/bin/python3.11; do
  if "$candidate" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(not (3, 11) <= sys.version_info[:2] < (3, 14))' 2>/dev/null; then
    unstructured_python="$(command -v "$candidate")"
    break
  fi
  [[ -z "${UNSTRUCTURED_PYTHON_BIN:-}" ]] || break
done
if [[ -z "$unstructured_python" ]]; then
  echo 'Unstructured benoetigt Python 3.11 bis 3.13 mit SSL und venv/ensurepip. UNSTRUCTURED_PYTHON_BIN setzen.' >&2
  exit 1
fi
venv=/opt/unstructured/.venv
if [[ -L "$venv" || ( -e "$venv" && ! -x "$venv/bin/python" ) ]] ||
  { [[ -x "$venv/bin/python" ]] && ! "$venv/bin/python" -I -B -c 'import sys; sys.exit(not (3, 11) <= sys.version_info[:2] < (3, 14))'; }; then
  echo "Vorhandene Unstructured-venv ist inkompatibel. Vor einem neuen Lauf separat sichern: $venv" >&2
  exit 1
fi
install_git_python_tool "Unstructured" "https://github.com/Unstructured-IO/unstructured.git" "/opt/unstructured" "" "$unstructured_python"
