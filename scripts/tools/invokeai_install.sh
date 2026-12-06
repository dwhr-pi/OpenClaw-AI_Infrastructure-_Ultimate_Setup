#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
confirm_heavy_install "InvokeAI" || exit 0
source "$ROOT_DIR/scripts/tools/helpers/simple_tool_common.sh"
venv=/opt/invokeai/.venv
if [[ -L "$venv" || (-e "$venv" && ! -x "$venv/bin/python") ]] ||
  { [[ -x "$venv/bin/python" ]] && ! "$venv/bin/python" -I -B -c 'import sys; sys.exit(sys.version_info[:2] != (3, 12))'; }; then
  echo "Vorhandene InvokeAI-venv ist nicht fuer Python 3.12 geeignet. Vor Wiederholung separat sichern: $venv" >&2
  exit 1
fi
python_bin="${INVOKEAI_PYTHON_BIN:-python3.12}"
if ! "$python_bin" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(sys.version_info[:2] != (3, 12))' 2>/dev/null; then
  python_bin="$(python3 -B "$ROOT_DIR/scripts/tools/helpers/media_python312.py" invokeai)" || exit 1
fi
"$python_bin" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(sys.version_info[:2] != (3, 12))'
python_bin="$(command -v "$python_bin")"
install_git_python_tool "InvokeAI" "https://github.com/invoke-ai/InvokeAI.git" "/opt/invokeai" "" "$python_bin"
