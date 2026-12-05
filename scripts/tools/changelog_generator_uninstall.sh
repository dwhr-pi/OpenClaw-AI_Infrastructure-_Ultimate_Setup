#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/changelog_generator/npm"
if [[ ! -d "$prefix/lib/node_modules/conventional-changelog-cli" ]]; then
  mark_tool_removed "Changelog_Generator"
  exit 0
fi
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_uninstall_Changelog_Generator" "Tool deinstallieren: Changelog Generator"
npm --prefix "$prefix" uninstall -g conventional-changelog-cli
mark_tool_removed "Changelog_Generator"
end_measurement "success"
