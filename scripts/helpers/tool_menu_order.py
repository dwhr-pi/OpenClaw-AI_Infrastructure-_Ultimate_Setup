"""Validate tool keys and order the core, alphabetical catalog and additions."""
import argparse
import os
from pathlib import Path
import re
import stat
import sys

CORE = ('Ollama', 'OpenClaw', 'Ruflo')
KEY = re.compile(r'[A-Za-z0-9_-]+')


def read_catalog(path, *, allow_empty=False):
    path = Path(path)
    if path.is_symlink() or (hasattr(path, 'is_junction') and path.is_junction()):
        raise ValueError('Linked baseline')
    before = path.stat()
    if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= 65536:
        raise ValueError('Invalid baseline size/type')
    descriptor = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0))
    with os.fdopen(descriptor, 'rb') as stream:
        opened = os.fstat(stream.fileno())
        if (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError('Baseline replaced before open')
        payload = stream.read(65537)
    if len(payload) > 65536:
        raise ValueError('Baseline grew beyond limit')
    result = []
    seen = set()
    for line in payload.decode('utf-8-sig').splitlines():
        if not line or line.startswith('#'):
            continue
        if not KEY.fullmatch(line) or line in seen or line in CORE:
            raise ValueError('Invalid or duplicate baseline key')
        result.append(line)
        seen.add(line)
    if not result and not allow_empty:
        raise ValueError('Empty baseline')
    return result


def read_baseline(path):
    return set(read_catalog(path))


def ordered(keys, baseline, additions=()):
    if len(keys) > 10000 or len(keys) != len(set(keys)) or any(not KEY.fullmatch(key) for key in keys):
        raise ValueError('Invalid or duplicate menu key')
    tracked = set(additions)
    if tracked & baseline:
        raise ValueError('Tool key belongs to both catalog and additions')
    present = set(keys)
    core = [key for key in CORE if key in present]
    existing = sorted(present & baseline, key=lambda key: (key.casefold(), key))
    tail = [key for key in additions if key in present]
    unlisted = [key for key in keys if key not in CORE and key not in baseline and key not in tracked]
    return core + existing + unlisted + tail


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline', required=True, type=Path)
    parser.add_argument('--additions', type=Path)
    parser.add_argument('keys', nargs='*')
    args = parser.parse_args(argv)
    try:
        additions = read_catalog(args.additions, allow_empty=True) if args.additions else ()
        result = ordered(args.keys, read_baseline(args.baseline), additions)
        if result:
            print('\n'.join(result))
        return 0
    except (OSError, ValueError):
        print('Tool-Sortierung fehlgeschlagen; Basis und Menueschluessel pruefen. Reihenfolge unveraendert.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
