"""Use the pinned Yarn Classic CLI without a global npm or Corepack setup."""
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

import gap_tools as common
import native_node
import webinar_releases as releases


VERSION = "1.22.22"
URL = f"https://github.com/yarnpkg/yarn/releases/download/v{VERSION}/yarn-{VERSION}.js"
SIZE = 5117265
SHA256 = "1ba910c84256998c4bf4b925857c2693adebdc962a2e3075f4f8b67045f45105"


def configure(base, env, prepare=False, approved=False):
    yarn = shutil.which("yarn", path=env.get("PATH", ""))
    if yarn:
        try:
            if common.run([yarn, "--version"], base, env) == VERSION:
                return
        except (OSError, subprocess.SubprocessError):
            pass
    parent = common.checked(base / "toolchain")
    slot = common.checked(parent / ("yarn-" + VERSION))
    entry = common.checked(slot / "yarn")
    if not slot.exists():
        denied = os.environ.get("OPENCLAW_BUILD_DEPS_DENY") == "1"
        if not prepare or denied or not (approved or native_node.confirm("Budibase: SHA256-geprueftes Yarn Classic privat bereitstellen?")):
            raise ValueError("Budibase: privates Yarn Classic wurde nicht freigegeben.")
        parent.mkdir(mode=0o700, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="yarn-stage-", dir=parent) as temporary:
            bundle = Path(temporary) / "bundle"
            bundle.mkdir(mode=0o700)
            script = bundle / "yarn"
            releases.download(URL, script, SIZE, SHA256)
            script.chmod(0o700)
            if common.run([str(script), "--version"], base, env) != VERSION:
                raise ValueError("Budibase: Yarn-Version stimmt nicht.")
            if slot.exists() or slot.is_symlink():
                raise ValueError("Budibase: privates Yarn-Ziel bereits belegt.")
            bundle.rename(slot)
    if not entry.is_file() or entry.stat().st_size != SIZE or hashlib.sha256(entry.read_bytes()).hexdigest() != SHA256:
        raise ValueError("Budibase: privates Yarn wurde veraendert.")
    if common.run([str(entry), "--version"], base, env) != VERSION:
        raise ValueError("Budibase: privates Yarn ist nicht ausfuehrbar.")
    env["PATH"] = str(slot) + os.pathsep + env.get("PATH", "")
