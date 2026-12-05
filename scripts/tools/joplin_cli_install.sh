#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/joplin_cli/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Joplin_CLI" "Tool installieren: Joplin CLI"
npm --prefix "$prefix" install -g joplin
test -x "$prefix/bin/joplin"
printf 'Aufruf: %s\n' "$prefix/bin/joplin"
mark_tool_installed "Joplin_CLI"
end_measurement "success"
