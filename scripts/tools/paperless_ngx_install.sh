#!/usr/bin/env bash
set -euo pipefail

case "${1:-install}" in
  --dry-run | --plan)
    echo 'Paperless-NGX: Native Installation und Update sind noch offen.'
    ;;
  install | update)
    echo 'Paperless-NGX: Kein freigegebener nativer Installations- oder Updatepfad verfuegbar.' >&2
    exit 3
    ;;
  *)
    echo 'Erlaubt: --dry-run, --plan, install, update.' >&2
    exit 2
    ;;
esac
