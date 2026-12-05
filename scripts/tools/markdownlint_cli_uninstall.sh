#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/markdownlint_cli/npm"
if [[ ! -d "$prefix/lib/node_modules/markdownlint-cli" ]]; then
  mark_tool_removed "Markdownlint_CLI"
  exit 0
fi
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_uninstall_Markdownlint_CLI" "Tool deinstallieren: Markdownlint CLI"
npm --prefix "$prefix" uninstall -g markdownlint-cli
mark_tool_removed "Markdownlint_CLI"
end_measurement "success"
