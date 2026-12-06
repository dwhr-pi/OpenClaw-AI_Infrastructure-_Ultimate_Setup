#!/bin/bash
TOOL_NAME="ControlNet"
TOOL_KEY="ControlNet"
TOOL_SLUG="controlnet"
TOOL_PACKAGES="diffusers git+https://github.com/huggingface/controlnet_aux.git@b1aac318b15c4e65a21bc516dc236ad4bf593d46 transformers accelerate safetensors"
TOOL_DESCRIPTION="ControlNet-Helfer für konditionierte Bildpipelines."
TOOL_OPENCLAW_NOTE="Ergänzt Visual- und Media-Pipelines mit stärker steuerbarer Bildgenerierung."
source "$(dirname "$0")/helpers/python_tool_common.sh"
install_python_tool
