#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
source "$ROOT_DIR/scripts/lib/common.sh"
prefix="${OPENCLAW_USER_DATA_DIR:-$HOME/.openclaw_ultimate_user_data}/tools/markdownlint_cli/npm"
source "$ROOT_DIR/scripts/tools/helpers/linux_node_path.sh"
require_linux_node 1 || exit 1
begin_measurement "tool_install_Markdownlint_CLI" "Tool installieren: Markdownlint CLI"
npm --prefix "$prefix" install -g markdownlint-cli@0.44.0
"$prefix/bin/markdownlint" --help >/dev/null
printf 'Aufruf: %s\n' "$prefix/bin/markdownlint"
mark_tool_installed "Markdownlint_CLI"
end_measurement "success"
