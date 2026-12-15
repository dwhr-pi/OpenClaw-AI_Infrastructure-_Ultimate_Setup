#!/usr/bin/env bash
# Source: https://github.com/ace-step/ACE-Step-1.5
set -euo pipefail
ROOT="$(cd "${BASH_SOURCE[0]%/*}/../.." && pwd)"
exec "${GAP_TOOLS_PYTHON_BIN:-python3}" -B "$ROOT/scripts/tools/helpers/gap_tools.py" ace_step_15_ui uninstall "$@"
