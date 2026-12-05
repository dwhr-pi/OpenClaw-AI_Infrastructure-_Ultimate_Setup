#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/release_please/npm"
if [[ ! -d "$prefix/lib/node_modules/release-please" ]]; then
  mark_tool_removed "Release_Please"
  exit 0
fi
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_uninstall_Release_Please" "Tool deinstallieren: Release Please"
npm --prefix "$prefix" uninstall -g release-please
mark_tool_removed "Release_Please"
end_measurement "success"
