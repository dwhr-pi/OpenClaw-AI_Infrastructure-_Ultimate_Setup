#!/bin/bash
# ==============================================================================
# ACTIVEPIECES_INSTALL.SH - Installation von Activepieces
# Activepieces ist eine Open-Source-Alternative zu Zapier für Workflow-Automatisierung.
# ==============================================================================

# Farben
GREEN="\033[0;32m"
BLUE="\033[0;34m"
RED="\033[0;31m"
YELLOW="\033[1;33m"
NC="\033[0m"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="${INSTALL_DIR:-$(cd "$SCRIPT_DIR/../.." && pwd)}"
# shellcheck disable=SC1091
source "$INSTALL_DIR/scripts/helpers/status_tracking.sh"
init_tool_tracking "Activepieces"

ACTIVEPIECES_DIR="/opt/activepieces"
ACTIVEPIECES_REPO_URL="${ACTIVEPIECES_REPO_URL:-https://github.com/activepieces/activepieces.git}"

echo -e "${BLUE}Starte Installation von Activepieces...${NC}"
echo -e "${YELLOW}Primaerquelle: ${ACTIVEPIECES_REPO_URL}${NC}"

# Keep the selected Node toolchain local to this installer.
if [[ -n "${ACTIVEPIECES_NODE_BIN_DIR:-}" ]]; then
  case "$ACTIVEPIECES_NODE_BIN_DIR" in
    /*) export PATH="$ACTIVEPIECES_NODE_BIN_DIR:$PATH" ;;
    *)
      echo 'ACTIVEPIECES_NODE_BIN_DIR muss ein absoluter Pfad sein.' >&2
      exit 1
      ;;
  esac
  if [[ ! -x "$ACTIVEPIECES_NODE_BIN_DIR/node" ]]; then
    echo 'Im angegebenen Verzeichnis fehlt ein ausfuehrbares node.' >&2
    exit 1
  fi
fi
if ! node -e 'process.exit(process.platform === "linux" && Number(process.versions.node.split(".")[0]) >= 22 ? 0 : 1)' 2>/dev/null; then
  echo 'Activepieces braucht natives Linux-Node.js >=22. Separat bereitstellen und ACTIVEPIECES_NODE_BIN_DIR auf dessen bin-Verzeichnis setzen.' >&2
  exit 1
fi

if command -v apt-get >/dev/null 2>&1; then
  sudo apt-get update &&
    sudo apt-get -o Dpkg::Use-Pty=0 install -y git ca-certificates curl build-essential unzip || exit 1
fi

install_bun_from_github() {
  local arch
  local bun_zip
  local tmp_dir
  local bun_url

  arch="$(uname -m)"
  case "$arch" in
    x86_64 | amd64)
      bun_zip="bun-linux-x64-baseline.zip"
      ;;
    aarch64 | arm64)
      bun_zip="bun-linux-aarch64.zip"
      ;;
    *)
      echo -e "${RED}Fehler: Bun GitHub-Release fuer Architektur '$arch' ist im Installer nicht hinterlegt.${NC}"
      return 1
      ;;
  esac

  bun_url="https://github.com/oven-sh/bun/releases/latest/download/${bun_zip}"
  tmp_dir="$(mktemp -d)"
  echo -e "${YELLOW}Bun fehlt. Installiere Bun als Build-Werkzeug aus GitHub-Release:${NC} $bun_url"
  curl -fsSL "$bun_url" -o "$tmp_dir/bun.zip"
  unzip -q "$tmp_dir/bun.zip" -d "$tmp_dir"
  sudo mkdir -p /opt/bun
  sudo cp "$tmp_dir"/*/bun /opt/bun/bun
  sudo chmod 0755 /opt/bun/bun
  sudo ln -sf /opt/bun/bun /usr/local/bin/bun
  rm -rf "$tmp_dir"
}

if ! command -v bun >/dev/null 2>&1; then
  install_bun_from_github || {
    echo -e "${RED}Fehler: Bun konnte nicht installiert werden. Activepieces verlangt laut Upstream Bun.${NC}"
    exit 1
  }
fi

if [[ -L "$ACTIVEPIECES_DIR" ]]; then
  echo "Ungueltiger Activepieces-Projektpfad: $ACTIVEPIECES_DIR" >&2
  exit 1
fi
if [[ -d "$ACTIVEPIECES_DIR/.git" ]]; then
  echo "Aktualisiere vorhandenen Activepieces-Checkout: $ACTIVEPIECES_DIR"
  git -C "$ACTIVEPIECES_DIR" pull --ff-only || exit 1
elif [[ -e "$ACTIVEPIECES_DIR" ]]; then
  echo "Belegtes Activepieces-Ziel ohne Git-Checkout: $ACTIVEPIECES_DIR" >&2
  exit 1
else
  sudo install -d -m 0755 -o "$(id -u)" -g "$(id -g)" -- "$ACTIVEPIECES_DIR" || exit 1
  if ! git -c http.version=HTTP/1.1 clone --depth 1 --filter=blob:none -- "$ACTIVEPIECES_REPO_URL" "$ACTIVEPIECES_DIR"; then
    rmdir -- "$ACTIVEPIECES_DIR" 2>/dev/null || true
    exit 1
  fi
fi

cd "$ACTIVEPIECES_DIR" || exit 1
if [ ! -f package.json ]; then
  echo -e "${RED}Fehler: Activepieces-Clone ist unvollstaendig, package.json fehlt in $ACTIVEPIECES_DIR.${NC}"
  echo -e "${YELLOW}pnpm wird bewusst nicht gestartet, damit der eigentliche Git-Fehler sichtbar bleibt.${NC}"
  exit 1
fi

export NPM_TOKEN="${NPM_TOKEN:-}"

# 2. Abhängigkeiten installieren mit Bun
echo -e "${BLUE}Installiere Abhängigkeiten für Activepieces mit Bun...${NC}"
if ! bun install; then
  echo -e "${RED}Fehler: bun install für Activepieces fehlgeschlagen.${NC}"
  exit 1
fi

# 3. Activepieces bauen
echo -e "${BLUE}Baue Activepieces mit Bun...${NC}"
if node -e 'const scripts=require("./package.json").scripts||{}; process.exit(Object.prototype.hasOwnProperty.call(scripts,"build") ? 0 : 1)' >/dev/null 2>&1; then
  if ! bun run build; then
    echo -e "${RED}Fehler: bun run build für Activepieces fehlgeschlagen.${NC}"
    exit 1
  fi
else
  echo -e "${YELLOW}Hinweis: Der aktuelle Activepieces-Upstream definiert keinen root-build Script in package.json.${NC}"
  echo -e "${YELLOW}Abhaengigkeiten wurden installiert; Start/Build muss projektbezogen nach Upstream-Dokumentation erfolgen.${NC}"
fi

# 4. Konfiguration und Start (Platzhalter)
echo -e "${YELLOW}Hinweis: Activepieces Konfiguration und Start als Service müssen eventuell manuell angepasst werden.${NC}"
echo -e "${YELLOW}Standardmäßig startet Activepieces auf Port 3000.${NC}"

echo -e "${GREEN}Activepieces Installation abgeschlossen.${NC}"
mark_current_tool_installed
