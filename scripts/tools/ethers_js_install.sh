#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/ethers_js/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Ethers_JS" "Tool installieren: Ethers.js"
npm --prefix "$prefix" install -g ethers
node -e 'require(process.argv[1])' "$prefix/lib/node_modules/ethers"
printf 'Modulpfad: %s\n' "$prefix/lib/node_modules/ethers"
mark_tool_installed "Ethers_JS"
end_measurement "success"
