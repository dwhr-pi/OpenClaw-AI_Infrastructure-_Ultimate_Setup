#!/bin/bash
TOOL_NAME="MCPO"
TOOL_KEY="MCPO"
TOOL_SLUG="mcpo"
TOOL_DESCRIPTION="MCP-zu-OpenAPI-Proxy für Toolserver, passend für Open WebUI und agentische HTTP-Integration."
TOOL_MODULE_TYPE="MCP-Toolserver-Scaffold"
TOOL_GIT_REPO="https://github.com/open-webui/mcpo.git"
TOOL_APT_PACKAGES="git"
TOOL_POST_INSTALL_FUNCTION=mcpo_install_python

mcpo_python_ok() {
  "$1" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(sys.version_info[:2] < (3, 11))' 2>/dev/null
}

mcpo_install_python() (
  cd "$TOOL_DIR" || return 1
  if [[ -L venv || ( -e venv && ! -x venv/bin/python ) ]] ||
    { [[ -x venv/bin/python ]] && ! venv/bin/python -I -B -c 'import sys; sys.exit(sys.version_info[:2] < (3, 11))'; }; then
    echo "Vorhandene MCPO-venv ist nicht kompatibel. Separat sichern: $TOOL_DIR/venv" >&2
    return 1
  fi
  if [[ ! -x venv/bin/python ]]; then
    "$mcpo_python" -I -B -m venv venv || return 1
  fi
  venv/bin/python -I -B -m pip install --upgrade pip setuptools wheel || return 1
  venv/bin/python -I -B -m pip install -e .
)

TOOL_PROMPT_EXAMPLE='# Beispielprompts für MCPO

```txt
Lege einen MCP-Proxy für lokale Toolserver an und beschreibe, wie Open WebUI und OpenClaw sicher über HTTP/OpenAPI darauf zugreifen.
```'
TOOL_OPENCLAW_NOTE="MCPO ist der zentrale Brückenbaustein, um stdio-basierte MCP-Server für Open WebUI, OpenClaw und andere OpenAPI-fähige Clients zugänglich zu machen."
source "$(dirname "$0")/helpers/scaffold_tool_common.sh"
mcpo_python=''
for candidate in "${MCPO_PYTHON_BIN:-python3}" python3.12 python3.11 /opt/openclaw-python/python-3.11.17/bin/python3.11; do
  if mcpo_python_ok "$candidate"; then
    mcpo_python="$(command -v "$candidate")"
    break
  fi
  [[ -z "${MCPO_PYTHON_BIN:-}" ]] || break
done
if [[ -z "$mcpo_python" ]]; then
  echo 'MCPO benoetigt Python ab 3.11 mit SSL und venv/ensurepip. MCPO_PYTHON_BIN auf einen passenden Interpreter setzen.' >&2
  exit 1
fi
install_scaffold_tool
