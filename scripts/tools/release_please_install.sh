#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/release_please/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Release_Please" "Tool installieren: Release Please"
npm --prefix "$prefix" install -g release-please
"$prefix/bin/release-please" --help >/dev/null
printf 'Aufruf: %s\n' "$prefix/bin/release-please"
mark_tool_installed "Release_Please"
end_measurement "success"
