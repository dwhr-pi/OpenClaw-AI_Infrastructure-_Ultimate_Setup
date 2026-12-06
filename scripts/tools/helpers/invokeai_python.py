"""Prepare the private Python prerequisite for InvokeAI."""
from contextlib import redirect_stdout
import sys

import archivebox_python
import gap_tools as common
import native_uv


if __name__ == "__main__":
    try:
        base, _, _ = common.paths("invokeai")
        spec = {"id": "invokeai", "name": "InvokeAI", "recipe": {
            "python_min": [3, 12], "python_max": [3, 13],
            "private_uv": native_uv.VERSION, "disk_mb": 40960,
        }}
        with redirect_stdout(sys.stderr), common.operation(base, "python_preflight", tool="InvokeAI"):
            python = archivebox_python.select(base, spec, allow_download=True, override="INVOKEAI_PYTHON_BIN")
        print(python)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
