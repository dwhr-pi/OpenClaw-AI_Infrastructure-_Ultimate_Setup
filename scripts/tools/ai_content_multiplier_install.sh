#!/usr/bin/env bash
set -euo pipefail

TOOL_NAME="AI-ContentMultiplier"
PROJECT_DIR="${AI_CONTENT_MULTIPLIER_PROJECT_DIR:-$HOME/content-multiplier}"
USER_DIR="${AI_CONTENT_MULTIPLIER_USER_DIR:-$HOME/.openclaw_ultimate_user_data/content-multiplier}"

usage() {
  cat <<'EOF'
AI-ContentMultiplier Workflow-Setup

Usage:
  bash scripts/tools/ai_content_multiplier_install.sh [--dry-run|--status|--update|--help]

Dieses Tool ist ein Workflow und installiert standardmaessig keine schweren
Abhaengigkeiten. Es bereitet lokale Konfigurations- und Ausgabeordner vor.
Ein gepruefter lokaler Checkout ist erforderlich. Den Pfad bei Bedarf mit
AI_CONTENT_MULTIPLIER_PROJECT_DIR setzen. --update bereitet die lokalen
Workflow-Daten aus dem vorhandenen Checkout erneut vor.
EOF
}

status() {
  echo "$TOOL_NAME Status"
  echo "Projektordner: $PROJECT_DIR"
  echo "User-Daten:    $USER_DIR"
  [[ -d "$PROJECT_DIR" ]] && echo "Projektordner: vorhanden" || echo "Projektordner: fehlt"
  [[ -f "$PROJECT_DIR/README.md" ]] && echo "Doku: vorhanden" || echo "Doku: fehlt"
  [[ -d "$USER_DIR" ]] && echo "User-Ordner: vorhanden" || echo "User-Ordner: fehlt"
  [[ -f "$USER_DIR/.env" ]] && echo "Lokale .env: vorhanden" || echo "Lokale .env: fehlt"
}

dry_run() {
  echo "Dry-run fuer $TOOL_NAME"
  if [[ ! -d "$PROJECT_DIR" ]]; then
    echo "Lokaler Projektordner fehlt: $PROJECT_DIR"
    echo "Voraussetzung: geprueften Checkout bereitstellen und AI_CONTENT_MULTIPLIER_PROJECT_DIR setzen."
    return 0
  else
    echo "Projektordner existiert bereits und wuerde nicht ueberschrieben: $PROJECT_DIR"
  fi
  echo "Wuerde User-Ordner anlegen: $USER_DIR"
  echo "Wuerde Ausgabeordner anlegen: $USER_DIR/output"
  echo "Wuerde .env.example nach $USER_DIR/.env kopieren, falls noch keine .env existiert."
  echo "Keine Cloud-Keys, keine Auto-Publishing-Funktion und keine schweren Abhaengigkeiten werden installiert."
}

ensure_project_dir() {
  if [[ -d "$PROJECT_DIR" ]]; then
    return 0
  fi
  echo "Lokaler Projektordner fehlt: $PROJECT_DIR" >&2
  echo "Keine freigegebene Standardquelle. Geprueften Checkout bereitstellen und AI_CONTENT_MULTIPLIER_PROJECT_DIR setzen." >&2
  return 1
}

install_workflow() {
  echo "Starte $TOOL_NAME Workflow-Setup..."
  ensure_project_dir
  mkdir -p "$USER_DIR/output"

  if [[ -f "$PROJECT_DIR/.env.example" && ! -f "$USER_DIR/.env" ]]; then
    cp "$PROJECT_DIR/.env.example" "$USER_DIR/.env"
    chmod 600 "$USER_DIR/.env" 2>/dev/null || true
    echo "Lokale Konfiguration erstellt: $USER_DIR/.env"
  elif [[ -f "$USER_DIR/.env" ]]; then
    echo "Lokale Konfiguration existiert bereits: $USER_DIR/.env"
  else
    echo "Hinweis: .env.example im Projektordner wurde nicht gefunden."
  fi

  cat >"$USER_DIR/README.local.md" <<EOF
# AI-ContentMultiplier lokale Arbeitsdaten

Dieser Ordner enthaelt lokale Konfiguration und Ergebnisse.

- Projekt-Doku: $PROJECT_DIR
- Ausgaben: $USER_DIR/output
- Konfiguration: $USER_DIR/.env

Keine API-Keys ins Repository schreiben.
EOF

  echo "$TOOL_NAME wurde als Workflow vorbereitet."
  echo "Naechster Schritt: OpenClaw-Profil aus $PROJECT_DIR/openclaw/ai-content-multiplier.agent.json pruefen."
}

case "${1:-}" in
  --help | -h)
    usage
    ;;
  --status)
    status
    ;;
  --dry-run | --plan)
    dry_run
    ;;
  --update)
    install_workflow
    ;;
  "")
    install_workflow
    ;;
  *)
    echo "Unbekannte Option: $1" >&2
    usage >&2
    exit 2
    ;;
esac
