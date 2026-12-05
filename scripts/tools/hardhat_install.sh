#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/hardhat/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Hardhat" "Tool installieren: Hardhat"
npm --prefix "$prefix" install -g hardhat
test -f "$prefix/lib/node_modules/hardhat/package.json"
printf 'Modulpfad: %s\n' "$prefix/lib/node_modules/hardhat"
mark_tool_installed "Hardhat"
end_measurement "success"
