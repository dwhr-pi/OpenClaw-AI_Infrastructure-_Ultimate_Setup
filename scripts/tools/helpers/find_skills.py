"""Pinned GitHub skill installer; never launches an agent, npm or skill commands."""
import argparse
from contextlib import contextmanager, redirect_stdout
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'lib'))
from installation_maintenance import maintenance_guard

REPO = Path(__file__).resolve().parents[3]
SOURCE = "https://github.com/vercel-labs/skills.git"
COMMIT = "a80e4c9d12d607631249d4d7d059f835d4b2f13a"
FILES = {"SKILL.md": "skills/find-skills/SKILL.md", "LICENSE": "LICENSE"}
AGENTS = {"claude-code": ".claude", "qwen-code": ".qwen"}


def checked(path):
    path = Path(os.path.abspath(path))
    for item in (path, *path.parents):
        try:
            info = item.lstat()
        except FileNotFoundError:
            continue
        # lstat detects broken links/reparse points without three separate
        # filesystem calls for every component of every checked file.
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValueError("Symlink/Junction im Zielpfad; nichts veraendert.")
    if path == REPO or REPO in path.parents:
        raise ValueError("Nutzerdaten/Skills duerfen nicht im Setup-Repository liegen.")
    return path


def layout():
    raw = Path(os.environ.get("OPENCLAW_USER_DATA_DIR", str(Path.home() / ".openclaw_ultimate_user_data")))
    if not raw.is_absolute() or raw == Path(raw.anchor):
        raise ValueError("Absoluten externen User-Workspace angeben, nicht Dateisystemwurzel.")
    base = checked(raw / "tools/find_skills")
    return base, checked(base / "source-ready.json")


def target_for(agent):
    return checked(Path.home() / AGENTS[agent] / "skills/find-skills")


def read_record(marker):
    if not marker.exists():
        return None
    data = json.loads(marker.read_text(encoding="utf-8"))
    if data.get("agent") not in AGENTS or data.get("commit") != COMMIT:
        raise ValueError("Unbekannter Status/Pin; zuerst manuell pruefen, kein Ueberschreiben.")
    if set(data.get("hashes", {})) != set(FILES):
        raise ValueError("Unvollstaendiger Besitznachweis; nichts loeschen.")
    return data


def digest(path):
    checked(path)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(source, *args):
    if args and args[0] == 'fetch':
        import native_build_process
        raw = os.environ.get('OPENCLAW_GIT_FETCH_TIMEOUT_SECONDS', '900')
        if raw != '0' and (not re.fullmatch(r'[0-9]{3,4}', raw) or not 180 <= int(raw) <= 3600):
            raise ValueError('OPENCLAW_GIT_FETCH_TIMEOUT_SECONDS: 0 ohne Zeitlimit oder 180 bis 3600 ganze Sekunden erforderlich.')
        timeout = None if raw == '0' else int(raw)
        env = {key: value for key, value in os.environ.items() if key.upper() in {
            'PATH', 'HOME', 'USERPROFILE', 'SYSTEMROOT', 'TEMP', 'TMP', 'LANG', 'LC_ALL',
            'HTTP_PROXY', 'HTTPS_PROXY', 'NO_PROXY', 'SSL_CERT_FILE', 'SSL_CERT_DIR', 'GIT_SSL_CAINFO'}}
        env.update(GIT_TERMINAL_PROMPT='0', GIT_LFS_SKIP_SMUDGE='1',
                   GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1', GIT_NOREPLACE_OBJECTS='1')
        options = list(args[1:])
        # Pinned source fetches must not add tag or submodule network requests.
        for option in reversed(('--progress', '--no-tags', '--no-recurse-submodules')):
            if option not in options:
                options.insert(0, option)
        command = ['git', '-c', 'core.hooksPath=' + os.devnull, '-c', 'credential.helper=',
                   '-c', 'core.fsmonitor=false', '-c', 'protocol.version=2', '-c', 'http.version=HTTP/1.1',
                   '-c', 'http.lowSpeedLimit=1024', '-c', 'http.lowSpeedTime=120',
                   '-C', str(source), 'fetch', *options]
        if timeout is None:
            command = [({'http.lowSpeedLimit=1024': 'http.lowSpeedLimit=0',
                         'http.lowSpeedTime=120': 'http.lowSpeedTime=0'}).get(value, value) for value in command]
            print('Git-Download: ausdruecklich kein automatisches Gesamtzeitlimit und keine '
                  'Mindestdatenrate/Stillstandsfrist. Ein Haenger kann unbegrenzt weiterlaufen; '
                  'manueller Abbruch mit Strg+C. Hoechstens zwei Versuche; kein anderer Pin/Host.', flush=True)
        else:
            print('Git-Download: Gesamtzeitbudget', timeout,
                  'Sekunden; HTTP/1.1; unter 1 KiB/s fuer 120s gilt als Transportstillstand;'
                  ' hoechstens ein Wiederholungsversuch, kein anderer Pin/Host.', flush=True)
        print('Git-Protokoll 2 angefordert; keine automatischen Tags oder Submodule.'
              ' Vollstaendige Git-Objekte, kein Partial-Clone-/Archiv-Fallback.', flush=True)
        deadline = None if timeout is None else time.monotonic() + timeout
        for attempt in range(2):
            remaining = None if deadline is None else deadline - time.monotonic()
            budget = remaining
            if budget is not None and budget <= 0:
                raise subprocess.TimeoutExpired(command, timeout)
            budget_label = 'kein automatisches Zeitlimit' if remaining is None else 'Restbudget: ' + str(round(remaining)) + ' s'
            print('Git-Download: Versuch', attempt + 1, 'von 2;', budget_label, flush=True)
            try:
                return native_build_process.run(command, source, env, timeout=budget, label='Git-Download')
            except (subprocess.TimeoutExpired, subprocess.CalledProcessError) as error:
                output = '\n'.join(value.decode('utf-8', errors='replace') if isinstance(value, bytes) else value
                                   for value in (error.output, error.stderr) if value).lower()
                dns_failure = isinstance(error, subprocess.CalledProcessError) and error.returncode == 128 and (
                    any(message in output for message in ('could not resolve host', 'could not resolve proxy',
                                                          'temporary failure in name resolution'))
                    or re.search(r'\bcurl (?:5|6)\b', output) is not None)
                if dns_failure:
                    print('DNS-/Namensaufloesung fuer Git-Ziel oder Proxy fehlgeschlagen;'
                          ' kein Modell-/Python-/Buildfehler. Keine Aenderung an DNS, WSL oder TLS.', flush=True)
                permanent = any(message in output for message in (
                    'authentication failed', 'could not read username', 'certificate',
                    'not our ref', "couldn't find remote ref", 'repository not found',
                    'permission denied', 'access denied'))
                slow_transfer = (isinstance(error, subprocess.CalledProcessError)
                                 and error.returncode == 128 and 'operation too slow' in output)
                transient = not permanent and (dns_failure or isinstance(error, subprocess.TimeoutExpired) or (
                    error.returncode == 128 and any(message in output for message in (
                        'curl 18', 'curl 28', 'curl 35', 'curl 52', 'curl 55', 'curl 56',
                        'curl 92', 'operation too slow', 'connection reset',
                        'remote end hung up unexpectedly', 'early eof'))))
                if attempt or not transient or (deadline is not None and time.monotonic() >= deadline):
                    if slow_transfer and not permanent:
                        print('Git-Transport bleibt zu langsam/unterbrochen; kein weiterer Versuch.'
                              ' Kein Python-/Modellfehler und kein Erfolgsnachweis.'
                              ' Netzwerk/Proxy separat pruefen; keine Systemaenderung vorgenommen.', flush=True)
                    raise
                if slow_transfer and deadline is not None:
                    # Tolerate delayed pack production without extending the shared deadline.
                    fallback = {'http.lowSpeedLimit=1024': 'http.lowSpeedLimit=128',
                                'http.lowSpeedTime=120': 'http.lowSpeedTime=300'}
                    command = [fallback.get(value, value)
                               for value in command]
                    print('Langsame Git-Uebertragung: letzter Versuch mit mindestens 128 Bytes/s'
                          ' statt 1024 Bytes/s; Stillstandsfenster hoechstens 300s im Restbudget.'
                          ' Identischer Pin/Host, unveraendertes Gesamtzeitbudget und TLS-Pruefung.', flush=True)
                if dns_failure:
                    # Back off only within the same total budget; never replace the resolver.
                    delay = 2.0 if deadline is None else min(2.0, max(0.0, deadline - time.monotonic()))
                    print('DNS-Neuversuch nach kurzer Pause:', round(delay, 2), 's.', flush=True)
                    time.sleep(delay)
                print('Git-Transport fehlgeschlagen; begrenzter Neuversuch am identischen Pin.'
                      ' Keine Checkout-/Installationsfreigabe aus diesem Fehler.', flush=True)
    result = subprocess.run(["git", "-c", "core.hooksPath=" + os.devnull,
                             "-c", "credential.helper=", "-C", str(source), *args], check=True,
                            capture_output=True, text=True, timeout=180,
                            env={**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_LFS_SKIP_SMUDGE": "1"})
    return result.stdout.strip()


def verify_source(source):
    checked(source / ".git")
    if (git(source, "rev-parse", "HEAD") != COMMIT or
            git(source, "remote", "get-url", "origin") != SOURCE or
            git(source, "status", "--porcelain", "--untracked-files=all")):
        raise ValueError("GitHub-Quelle fremd/veraendert; kein Reset oder latest-Upgrade.")
    for name in FILES.values():
        path = checked(source / name)
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError("Quell-Skill/Lizenz fehlt.")
    if "name: find-skills" not in (source / FILES["SKILL.md"]).read_text(encoding="utf-8"):
        raise ValueError("Unerwarteter Skill-Name.")


def fetch(base):
    source = checked(base / "source")
    if source.exists():
        verify_source(source)
        return source
    stage = Path(tempfile.mkdtemp(prefix="download-", dir=base))
    try:
        git(stage, "init", "--initial-branch=main")
        git(stage, "remote", "add", "origin", SOURCE)
        git(stage, "fetch", "--depth=1", "origin", COMMIT)
        git(stage, "checkout", "--detach", "FETCH_HEAD")
        verify_source(stage)
        stage.rename(source)
    finally:
        # Only this invocation's newly created staging directory is disposable.
        if stage.exists() and checked(stage).parent == checked(base):
            shutil.rmtree(stage)
    return source


def read_build_ram_kib():
    memory = Path("/proc/meminfo")
    if not memory.is_file():
        if sys.platform == "linux":
            raise ValueError("RAM-Reserve nicht messbar: /proc/meminfo fehlt.")
        return
    fields = dict(line.split(":", 1) for line in memory.read_text().splitlines() if ":" in line)
    # Free pages alone form a conservative lower bound on older or filtered kernels.
    value = fields.get("MemAvailable", fields.get("MemFree", ""))
    match = re.fullmatch(r"\s*(\d+)\s+kB\s*", value)
    if not match:
        raise ValueError("RAM-Reserve nicht messbar: MemAvailable oder MemFree in /proc/meminfo pruefen.")
    total = re.fullmatch(r"\s*(\d+)\s+kB\s*", fields.get("MemTotal", ""))
    return int(match[1]), int(total[1]) if total else None


def require_available_ram(minimum_mb):
    measurement = read_build_ram_kib()
    if measurement is None:
        return
    available, total = measurement
    if available < minimum_mb * 1024:
        detail = ""
        if total is not None and total < minimum_mb * 1024:
            detail = (f" Das Linux-System sieht insgesamt nur {total // 1024} MiB RAM. "
                      "Die Mindestreserve kann auch ohne weitere laufende Anwendungen nicht erreicht werden.")
            if os.environ.get("WSL_DISTRO_NAME") or (
                sys.platform == "linux" and "microsoft-standard-wsl2" in os.uname().release.lower()
            ):
                detail += (" Unter WSL2 das RAM-Limit in den Windows-WSL-Einstellungen prüfen. "
                           "Siehe docs/NATIVE_BUILD_RECOVERY.md#ram-reserve-unter-wsl2.")
        raise ValueError(f"Zu wenig verfuegbarer RAM: {available // 1024} MiB gemessen, "
                         f"mindestens {minimum_mb} MiB Reserve erforderlich." + detail)


def resources(base, target):
    for location in (base, target):
        while not location.exists():
            location = location.parent
        free = shutil.disk_usage(location).free
        print("Freie Disk vor Start (MiB):", free // 1024**2)
        if free < 256 * 1024**2:
            raise ValueError("Speicherplatzmangel: mindestens 256 MiB Reserve erforderlich.")
    require_available_ram(256)
    if os.environ.get("WSL_DISTRO_NAME") and Path("/mnt/c").is_dir():
        free = shutil.disk_usage("/mnt/c").free
        print("Freier Windows-Host-Speicher C: (MiB):", free // 1024**2)
        if free < 512 * 1024**2:
            raise ValueError("Windows-Host-Speicherplatzmangel: mindestens 512 MiB Reserve.")


class Tee:
    def __init__(self, terminal, log):
        self.terminal, self.log = terminal, log

    def write(self, text):
        self.terminal.write(text)
        self.log.write(text)
        self.log.flush()

    def flush(self):
        self.terminal.flush()
        self.log.flush()


@contextmanager
def operation(base, mode, tool="Find_Skills"):
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    logs = checked(base.parent.parent / "install_logs")
    logs.mkdir(parents=True, exist_ok=True, mode=0o700)
    fd, path = tempfile.mkstemp(prefix=tool.lower() + "_" + mode + "_", suffix=".log", dir=logs)
    with os.fdopen(fd, "w", encoding="utf-8") as log, maintenance_guard(base.parent.parent), redirect_stdout(Tee(sys.stdout, log)):
        print(tool + ":", mode, "Log:", path)
        lock = checked(base / "operation.lock")
        locked = False
        started = time.monotonic()
        try:
            try:
                lock.mkdir(mode=0o700)
            except FileExistsError as exc:
                raise FileExistsError(
                    f"Installationssperre vorhanden: {lock}. Laufende Installation abwarten. "
                    "Nach einem Abbruch zuerst nur prüfen: "
                    f"python3 -I -B scripts/operations/reset_installation.py --check --tool {base.name}. "
                    "Siehe docs/INSTALLATION_RESET.md."
                ) from exc
            locked = True
            yield
            print("Ergebnis: success; Dauer(s):", round(time.monotonic() - started))
        except Exception as exc:
            print("Ergebnis: failed;", str(exc))
            raise
        finally:
            if locked:
                lock.rmdir()
            print("Freie Disk nachher (MiB):", shutil.disk_usage(base).free // 1024**2)


def verify_owned(target, record, allow_missing=False):
    if target.exists() and set(p.name for p in target.iterdir()) - set(FILES):
        raise ValueError("Zusaetzliche Skill-Dateien vorhanden; nichts ueberschrieben/geloescht.")
    for name, expected in record["hashes"].items():
        path = checked(target / name)
        if allow_missing and not path.exists():
            continue
        if not path.is_file() or digest(path) != expected:
            raise ValueError("Skill lokal veraendert/unvollstaendig; vor Reparatur sichern.")


def install(base, marker, agent, record):
    target = target_for(agent)
    resources(base, target)
    if record:
        if record["agent"] != agent:
            raise ValueError("Anderer Agent registriert; zuerst bewusst deinstallieren.")
        verify_source(base / "source")
        verify_owned(target, record)
        print("Bereits unveraendert installiert; kein Download/Upgrade.")
        return
    if target.exists() and any(target.iterdir()):
        raise ValueError("Vorhandenen fremden Skill nicht ueberschreiben; manuell pruefen.")
    source = fetch(base)
    print((source / "LICENSE").read_text(encoding="utf-8"))
    print((source / FILES["SKILL.md"]).read_text(encoding="utf-8"))
    print("Ziel:", target)
    print("Skill-Anweisungen koennen Agenten zu Netzwerk-/npx-Aufrufen auffordern.")
    print("Kein technischer Sicherheitsfilter; weitere Skills nur nach Einzelpruefung.")
    policy = os.environ.get("FIND_SKILLS_ACCEPT", "ask")
    if policy == "ask":
        accepted = sys.stdin.isatty() and input("Diesen Skill aktivieren? [(j)a/(N)ein]: ").strip().lower() == "j"
    elif policy in ("0", "1"):
        accepted = policy == "1"
    else:
        raise ValueError("FIND_SKILLS_ACCEPT: nur ask, 0 oder 1.")
    if not accepted:
        raise ValueError("Nicht akzeptiert; keine Agentenaktivierung, Quelle bleibt zur Pruefung.")
    created = []
    made_target = not target.exists()
    try:
        target.mkdir(parents=True, exist_ok=True, mode=0o700)
        for name, relative in FILES.items():
            destination = checked(target / name)
            with destination.open("xb") as stream:
                created.append(destination)
                stream.write((source / relative).read_bytes())
            destination.chmod(0o600)
        data = {"commit": COMMIT, "agent": agent,
                "hashes": {name: digest(target / name) for name in FILES}}
        with marker.open("x", encoding="utf-8") as stream:
            created.append(marker)
            json.dump(data, stream)
        marker.chmod(0o600)
    except Exception:
        for path in reversed(created):
            path.unlink()
        if made_target and target.exists():
            target.rmdir()
        print("Rollback: nur in diesem Versuch neu angelegte Skill-Dateien entfernt.")
        raise
    print("Find_Skills aus GitHub installiert. Agent neu laden; keine CLI/Agentenausfuehrung getestet.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="install",
                        choices=("install", "update", "repair", "uninstall",
                                 "doctor", "check", "status", "plan"))
    parser.add_argument("--agent", choices=AGENTS, default=os.environ.get("FIND_SKILLS_AGENT"))
    args = list(sys.argv[1:] if argv is None else argv)
    aliases = {"--dry-run": "plan", "--repair": "repair", "--uninstall": "uninstall",
               "--check": "check", "--status": "status"}
    if "--dry-run" in args:
        args.remove("--dry-run")
        if args and args[0] in ("install", "update", "repair", "uninstall", "check", "status", "doctor", "--uninstall", "--repair"):
            args.pop(0)
        args.insert(0, "plan")
    if args:
        args[0] = aliases.get(args[0], args[0])
    opts = parser.parse_args(args)
    base, marker = layout()
    if opts.mode == "plan":
        print("GitHub:", SOURCE, "Commit:", COMMIT)
        print("Installiert nur SKILL.md + MIT-Lizenz nach Zustimmung; kein Node/npm/Docker.")
        print("Ziel:", target_for(opts.agent or "claude-code"))
        print("Workspace:", base, "Reserve: Disk/RAM 256 MiB; WSL C: 512 MiB.")
        return 0
    record = read_record(marker)
    agent = opts.agent or (record["agent"] if record else "claude-code")
    if opts.mode in ("doctor", "check", "status"):
        installed = False
        if record and record["agent"] == agent:
            try:
                verify_source(base / "source")
                verify_owned(target_for(record["agent"]), record)
                installed = True
            except (ValueError, OSError, subprocess.SubprocessError):
                pass
        print(json.dumps({"installed": installed, "agent": agent, "cli_built": False}))
        return 0 if installed or opts.mode == "status" else 1
    with operation(base, opts.mode.replace("--", "")):
        print("GitHub-Pin:", COMMIT)
        if opts.mode == "uninstall":
            if record:
                target = target_for(record["agent"])
                verify_owned(target, record, allow_missing=True)
                for name in FILES:
                    path = target / name
                    if path.exists():
                        path.unlink()
                if target.exists():
                    target.rmdir()
                marker.unlink()
            print("Skill entfernt. GitHub-Quelle und Logs bleiben; keine Node-/Agenten-/Basiswerkzeuge entfernt.")
        else:
            install(base, marker, agent, record)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print("Find_Skills-Fehler:", error, file=sys.stderr)
        sys.exit(1)
