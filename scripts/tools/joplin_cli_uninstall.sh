#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/joplin_cli/npm"
if [[ ! -d "$prefix/lib/node_modules/joplin" ]]; then
  mark_tool_removed "Joplin_CLI"
  exit 0
fi
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_uninstall_Joplin_CLI" "Tool deinstallieren: Joplin CLI"
npm --prefix "$prefix" uninstall -g joplin
mark_tool_removed "Joplin_CLI"
end_measurement "success"
