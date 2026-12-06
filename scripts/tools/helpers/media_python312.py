"""Prepare the private Python 3.12 prerequisite for selected media installers."""
from contextlib import redirect_stdout
import sys

import archivebox_python
import gap_tools as common
import native_uv


if __name__ == "__main__":
    try:
        tool = sys.argv[1]
        name, workspace, override, disk = {
            "invokeai": ("InvokeAI", "invokeai", "INVOKEAI_PYTHON_BIN", 40960),
            "just_dub_it": ("Just Dub It", "just_dub_it_python", "JUST_DUB_IT_PYTHON_BIN", 4096),
        }[tool]
        base, _, _ = common.paths(workspace)
        spec = {"id": tool, "name": name, "recipe": {
            "python_min": [3, 12], "python_max": [3, 13],
            "private_uv": native_uv.VERSION, "disk_mb": disk,
        }}
        with redirect_stdout(sys.stderr), common.operation(base, "python_preflight", tool=name.replace(" ", "_")):
            python = archivebox_python.select(base, spec, allow_download=True, override=override)
        print(python)
    except (OSError, ValueError, IndexError, KeyError) as error:
        sys.exit(str(error))
