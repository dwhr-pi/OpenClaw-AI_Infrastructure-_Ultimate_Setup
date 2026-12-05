#!/bin/bash
TOOL_NAME="LLaMA_Factory"
TOOL_KEY="LLaMA_Factory"
TOOL_SLUG="llama_factory"
TOOL_DESCRIPTION="GitHub-basierter Trainings- und Evaluationsstack für Fine-Tuning, Adapterschichten und Modelltests."
TOOL_MODULE_TYPE="LLM-Fine-Tuning-Toolchain"
TOOL_GIT_REPO="https://github.com/hiyouga/LLaMA-Factory.git"
TOOL_APT_PACKAGES="git build-essential"
TOOL_POST_INSTALL_FUNCTION=llama_factory_install_python

llama_factory_python_ok() {
  "$1" -I -B -c 'import sys, ssl, venv, ensurepip; sys.exit(sys.version_info[:2] < (3, 11))' 2>/dev/null
}

llama_factory_install_python() (
  cd "$TOOL_DIR" || return 1
  if [[ -L venv || ( -e venv && ! -x venv/bin/python ) ]] ||
    { [[ -x venv/bin/python ]] && ! venv/bin/python -I -B -c 'import sys; sys.exit(sys.version_info[:2] < (3, 11))'; }; then
    echo "Vorhandene LLaMA-Factory-venv ist nicht kompatibel. Separat sichern: $TOOL_DIR/venv" >&2
    return 1
  fi
  if [[ ! -x venv/bin/python ]]; then
    "$llama_python" -I -B -m venv venv || return 1
  fi
  venv/bin/python -I -B -m pip install --upgrade pip setuptools wheel || return 1
  if [[ -f requirements.txt ]]; then
    venv/bin/python -I -B -m pip install -r requirements.txt || return 1
  fi
  venv/bin/python -I -B -m pip install -e .
)

TOOL_PROMPT_EXAMPLE='# Beispielprompts für LLaMA Factory

```txt
Richte ein LoRA-Fine-Tuning für einen Instruktionsdatensatz ein, erkläre die Trainingskonfiguration und schlage Evaluationsschritte vor.
```'
TOOL_OPENCLAW_NOTE="Passt zum LLM-Builder-Profil als strukturierter Trainings- und Evaluationspfad aus GitHub-Quellen."
source "$(dirname "$0")/helpers/scaffold_tool_common.sh"
llama_python=''
for candidate in "${LLAMA_FACTORY_PYTHON_BIN:-python3}" python3.12 python3.11 /opt/openclaw-python/python-3.11.17/bin/python3.11; do
  if llama_factory_python_ok "$candidate"; then
    llama_python="$(command -v "$candidate")"
    break
  fi
  [[ -z "${LLAMA_FACTORY_PYTHON_BIN:-}" ]] || break
done
if [[ -z "$llama_python" ]]; then
  echo 'LLaMA Factory benoetigt Python ab 3.11 mit SSL und venv/ensurepip. LLAMA_FACTORY_PYTHON_BIN auf einen passenden Interpreter setzen.' >&2
  exit 1
fi
install_scaffold_tool
