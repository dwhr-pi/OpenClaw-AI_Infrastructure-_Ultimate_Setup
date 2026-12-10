"""Prepare the pinned compiler for existing shell-based Go installers."""
from contextlib import redirect_stdout
from pathlib import Path
import sys

import gap_tools as common
import native_go


TOOLS = {"actionlint": ("Actionlint", 25), "clawbake": ("Clawbake", 25),
         "github_cli": ("GitHub_CLI", 27)}


def main(tool):
    name, minor = TOOLS[tool]
    base, _, _ = common.paths(tool)
    if sys.platform != "linux" or base == Path.home():
        raise ValueError("Private Go-Buildwerkzeuge erfordern einen separaten Linux-Workspace.")
    spec = {"id": tool, "name": name, "recipe": {"go_min": [1, minor, 0]}}
    with redirect_stdout(sys.stderr), common.operation(base, "go_preflight", tool=name):
        common.reserve(base, {"reserve_mb": 4096})
        binary, _ = native_go.select(base, spec, allow_download=True)
    print(binary)


if __name__ == "__main__":
    try:
        main(sys.argv[1])
    except (OSError, ValueError, KeyError) as error:
        sys.exit(str(error))
