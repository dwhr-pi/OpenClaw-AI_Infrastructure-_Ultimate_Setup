#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck disable=SC1091
source "$ROOT_DIR/scripts/lib/common.sh"

ACTIONLINT_DIR="${ACTIONLINT_DIR:-/opt/actionlint}"
ACTIONLINT_REPO_URL="${ACTIONLINT_REPO_URL:-https://github.com/rhysd/actionlint.git}"

begin_measurement "tool_install_Actionlint" "Tool installieren: Actionlint"

echo "Starte Installation von Actionlint aus GitHub-Quelle..."
echo "Primaerquelle: $ACTIONLINT_REPO_URL"
ensure_base_apt_packages git ca-certificates

export GOTOOLCHAIN=local GOENV=off GOWORK=off GOTELEMETRY=off
if [[ -z "${ACTIONLINT_GO_BIN:-}" ]]; then
  source "$ROOT_DIR/scripts/tools/helpers/linux_go_path.sh"
  if ! require_linux_go 25 actionlint; then
    end_measurement failed
    exit 1
  fi
fi
go_bin="${ACTIONLINT_GO_BIN:-go}"
go_version="$("$go_bin" version 2>/dev/null || true)"
if [[ ! "$go_version" =~ ^go[[:space:]]version[[:space:]]go([0-9]+)\.([0-9]+)(\.[0-9]+)?[[:space:]]linux/ ]]; then
  echo 'Actionlint braucht natives Linux-Go >= 1.25.0. ACTIONLINT_GO_BIN auf ein passendes Go setzen.' >&2
  end_measurement failed
  exit 1
fi
if ((BASH_REMATCH[1] < 1 || (BASH_REMATCH[1] == 1 && BASH_REMATCH[2] < 25))); then
  echo "Actionlint braucht Go >= 1.25.0. Gefunden: $go_version. ACTIONLINT_GO_BIN auf ein passendes Go setzen." >&2
  end_measurement failed
  exit 1
fi
go_bin="$(command -v "$go_bin")"

if [[ -L "$ACTIONLINT_DIR" || (-e "$ACTIONLINT_DIR" && ! -d "$ACTIONLINT_DIR") ]]; then
  echo "Ungueltiger Actionlint-Projektpfad: $ACTIONLINT_DIR" >&2
  end_measurement failed
  exit 1
fi

if [ -d "$ACTIONLINT_DIR/.git" ]; then
  echo "Actionlint Repository existiert bereits unter $ACTIONLINT_DIR. Aktualisiere Repository..."
  git -C "$ACTIONLINT_DIR" pull --ff-only || {
    echo "Warnung: Git-Update war nicht moeglich. Vorhandene lokale Kopie wird verwendet."
  }
elif [ -e "$ACTIONLINT_DIR" ] && [ "$(find "$ACTIONLINT_DIR" -mindepth 1 -maxdepth 1 2>/dev/null | wc -l)" -gt 0 ]; then
  echo "Fehler: $ACTIONLINT_DIR existiert, ist aber kein leeres Git-Repository."
  echo "Bitte Verzeichnis pruefen oder Actionlint vorher deinstallieren."
  end_measurement "failed"
  exit 1
else
  if [[ ! -d "$ACTIONLINT_DIR" ]]; then
    sudo install -d -m 0755 -o "$(id -u)" -g "$(id -g)" -- "$ACTIONLINT_DIR"
  fi
  git clone "$ACTIONLINT_REPO_URL" "$ACTIONLINT_DIR"
fi

cd "$ACTIONLINT_DIR"
echo "Baue Actionlint CLI..."
if ! "$go_bin" build -o actionlint ./cmd/actionlint; then
  echo "Hinweis: ./cmd/actionlint konnte nicht gebaut werden, versuche Root-Package..."
  "$go_bin" build -o actionlint .
fi

sudo install -m 0755 "$ACTIONLINT_DIR/actionlint" /usr/local/bin/actionlint
/usr/local/bin/actionlint --version

mark_tool_installed "Actionlint"
end_measurement "success"
