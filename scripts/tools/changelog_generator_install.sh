#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/changelog_generator/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Changelog_Generator" "Tool installieren: Changelog Generator"
npm --prefix "$prefix" install -g conventional-changelog-cli
"$prefix/bin/conventional-changelog" --help >/dev/null
printf 'Aufruf: %s\n' "$prefix/bin/conventional-changelog"
mark_tool_installed "Changelog_Generator"
end_measurement "success"
