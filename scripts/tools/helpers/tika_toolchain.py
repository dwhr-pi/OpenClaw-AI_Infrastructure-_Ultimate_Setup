"""Build dependencies for the pinned Apache Tika source recipe."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

import gap_tools as common
import native_build_deps
import webinar_releases as releases


VERSION = "3.10.0"
MAVEN_DIR = "apache-maven-" + VERSION
MAVEN_URL = f"https://repo.maven.apache.org/maven2/org/apache/maven/apache-maven/{VERSION}/{MAVEN_DIR}-bin.zip"
MAVEN_SHA256 = "1f6d9909266510f039f59aa0e13dcd2c66da85f043e56276e41f2918f8bddaff"
MAVEN_SIZE = 10102082
ENTRY = MAVEN_DIR + "/bin/mvn"
RECORD = {"repo": "apache/maven", "version": VERSION}


def version(binary, flag, base, env):
    try:
        result = subprocess.run([str(binary), flag], cwd=base, env=env, check=True,
                                capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return ""
    return result.stdout + result.stderr


def jdk(base, env):
    on_path = shutil.which("javac", path=env.get("PATH", ""))
    candidates = [Path(on_path).resolve().parent.parent] if on_path else []
    candidates.extend(sorted(Path("/usr/lib/jvm").glob("java-17-openjdk-*")))
    for home in candidates:
        if (re.search(r"^javac 17(?:[.\s]|$)", version(home / "bin/javac", "-version", base, env))
                and re.search(r'version "17(?:[."]|$)', version(home / "bin/java", "-version", base, env))):
            return home
    return None


def maven_ok(binary, base, env):
    match = re.search(r"Apache Maven (\d+)\.(\d+)", version(binary, "--version", base, env))
    return bool(match and tuple(map(int, match.groups())) >= (3, 9))


def private_maven(base, env, prepare, approved):
    parent = common.checked(base / "toolchain")
    slot = common.checked(parent / MAVEN_DIR)
    payload = common.checked(slot / "app")
    marker = common.checked(slot / "release-ready.json")
    if slot.exists():
        record = releases.validate_record(payload, marker, RECORD, full=True)
        if record.get("entry") != ENTRY or record.get("artifact_sha256") != MAVEN_SHA256:
            raise ValueError("Tika: privater Maven-Nachweis stimmt nicht.")
        return common.checked(payload / ENTRY)
    denied = os.environ.get("OPENCLAW_BUILD_DEPS_DENY") == "1"
    if prepare and not denied and not approved and sys.stdin.isatty():
        print("Apache Tika: SHA256-geprueftes Maven 3.10.0 privat bereitstellen? [j/N]", flush=True)
        try:
            approved = input().strip().lower() in ("j", "ja", "y", "yes")
        except EOFError:
            approved = False
    if denied or not prepare or not approved:
        raise ValueError("Apache Tika braucht Maven >=3.9. Privater Download wurde nicht freigegeben.")
    common.reserve(base, {"reserve_mb": 16384 + 128})
    parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="maven-stage-", dir=parent) as temporary:
        stage = Path(temporary)
        bundle = stage / "bundle"
        app = bundle / "app"
        app.mkdir(mode=0o700, parents=True)
        archive = stage / "maven.zip"
        releases.download(MAVEN_URL, archive, MAVEN_SIZE, MAVEN_SHA256)
        releases.unpack(archive, app)
        binary = common.checked(app / ENTRY)
        binary.chmod(0o700)
        if not maven_ok(binary, base, env):
            raise ValueError("Tika: Maven-Archiv enthaelt keinen passenden Programmeinstieg.")
        record = dict(RECORD, artifact_sha256=MAVEN_SHA256, entry=ENTRY, hashes=releases.inventory(app))
        (bundle / marker.name).write_text(json.dumps(record) + "\n", encoding="utf-8")
        if slot.exists() or slot.is_symlink():
            raise ValueError("Tika: Maven-Ziel inzwischen belegt.")
        bundle.rename(slot)
    return common.checked(payload / ENTRY)


def configure(base, spec, env, prepare=False, approved=False):
    home = jdk(base, env)
    if home is None and prepare:
        native_build_deps.prepare(spec, approved=approved)
        home = jdk(base, env)
    if home is None:
        raise ValueError("Apache Tika: Java und javac aus einem JDK 17 erforderlich.")
    env["JAVA_HOME"] = str(home)
    env["PATH"] = str(home / "bin") + os.pathsep + env.get("PATH", "")
    binary = shutil.which("mvn", path=env["PATH"])
    if not binary or not maven_ok(binary, base, env):
        binary = private_maven(base, env, prepare, approved)
        if not maven_ok(binary, base, env):
            raise ValueError("Apache Tika: Privates Maven nicht ausfuehrbar.")
        env["PATH"] = str(binary.parent) + os.pathsep + env["PATH"]
