"""Enable systemd on the next boot of this WSL2 distribution."""

import os
from pathlib import Path
import re
import stat
import sys
import tempfile


CONF = Path("/etc/wsl.conf")


def enable_systemd(text):
    lines = text.splitlines(keepends=True)
    sections = [(i, match[1]) for i, line in enumerate(lines)
                if (match := re.fullmatch(r"\s*\[([^]]+)\]\s*(?:[#;].*)?", line.strip()))]
    boots = [i for i, section in sections if section.lower() == "boot"]
    if len(boots) > 1:
        raise ValueError("Mehrere [boot]-Abschnitte in /etc/wsl.conf. Konfiguration zuerst prüfen.")
    if not boots:
        return text + ("\n" if text and not text.endswith("\n") else "") + "[boot]\nsystemd=true\n"
    start = boots[0]
    end = next((i for i, _ in sections if i > start), len(lines))
    settings = [i for i in range(start + 1, end) if re.match(r"^\s*systemd\s*=", lines[i], re.IGNORECASE)]
    if len(settings) > 1:
        raise ValueError("Mehrere systemd-Einstellungen in /etc/wsl.conf. Konfiguration zuerst prüfen.")
    if settings:
        i = settings[0]
        if not re.fullmatch(r"\s*systemd\s*=\s*(?:true|false)\s*(?:[#;].*)?", lines[i].strip(), re.I):
            raise ValueError("Unbekannte systemd-Einstellung in /etc/wsl.conf.")
        lines[i] = re.sub(r"(=\s*)(?:true|false)", r"\g<1>true", lines[i], count=1, flags=re.I)
    else:
        if end and not lines[end - 1].endswith("\n"):
            lines[end - 1] += "\n"
        lines.insert(end, "systemd=true\n")
    return "".join(lines)


def prepare():
    if os.getuid() != 0:
        raise ValueError("Die genehmigte Änderung an /etc/wsl.conf benötigt sudo.")
    if "microsoft-standard" not in os.uname().release.lower():
        raise ValueError("Dieser Konfigurationsweg ist nur für WSL2 vorgesehen.")
    if Path("/proc/1/comm").read_text().strip() == "systemd":
        print("systemd ist bereits aktiv.")
        return
    if Path("/sbin/init").resolve().name != "systemd" or not os.access("/sbin/init", os.X_OK):
        raise ValueError("systemd und die Anbindung als init sind in dieser Distribution nicht eingerichtet.")
    snapshot = None
    original = b""
    try:
        fd = os.open(CONF, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        pass
    else:
        with os.fdopen(fd, "rb") as stream:
            snapshot = os.fstat(stream.fileno())
            if (not stat.S_ISREG(snapshot.st_mode) or snapshot.st_nlink != 1
                    or snapshot.st_uid != 0 or snapshot.st_mode & 0o022):
                raise ValueError("Unsichere /etc/wsl.conf; nichts geändert.")
            original = stream.read(65537)
            if len(original) > 65536:
                raise ValueError("/etc/wsl.conf ist zu groß; nichts geändert.")
    proposed = enable_systemd(original.decode("utf-8")).encode("utf-8")
    if proposed == original:
        print("systemd ist bereits für den nächsten Start konfiguriert.")
        return
    if snapshot:
        with tempfile.NamedTemporaryFile(prefix=".wsl.conf.backup-", dir=CONF.parent, delete=False) as backup:
            backup.write(original)
        print("Sicherung:", backup.name)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(prefix=".wsl.conf.pending-", dir=CONF.parent, delete=False) as stream:
            pending = Path(stream.name)
            stream.write(proposed)
            os.fchmod(stream.fileno(), stat.S_IMODE(snapshot.st_mode) if snapshot else 0o644)
        current = CONF.lstat() if os.path.lexists(CONF) else None
        identity = lambda info: (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_nlink,
                                 info.st_size, info.st_mtime_ns, info.st_ctime_ns) if info else None
        if identity(current) != identity(snapshot):
            raise ValueError("/etc/wsl.conf wurde zwischenzeitlich geändert; nichts ersetzt.")
        os.replace(pending, CONF)
    finally:
        if pending:
            pending.unlink(missing_ok=True)
    print("systemd ist für den nächsten Start dieser WSL-Distribution konfiguriert. Kein Neustart durchgeführt.")


if __name__ == "__main__":
    if sys.argv[1:] != ["--apply"]:
        sys.exit("Explizite Freigabe mit --apply erforderlich.")
    try:
        prepare()
    except (OSError, ValueError) as error:
        sys.exit(str(error))
