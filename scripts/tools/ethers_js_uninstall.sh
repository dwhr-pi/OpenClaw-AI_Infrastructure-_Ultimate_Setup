#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/ethers_js/npm"
if [[ ! -d "$prefix/lib/node_modules/ethers" ]]; then
  mark_tool_removed "Ethers_JS"
  exit 0
fi
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_uninstall_Ethers_JS" "Tool deinstallieren: Ethers.js"
npm --prefix "$prefix" uninstall -g ethers
mark_tool_removed "Ethers_JS"
end_measurement "success"
