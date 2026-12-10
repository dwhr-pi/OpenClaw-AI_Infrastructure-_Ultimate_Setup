"""Create a local provenance record for a user-selected audio asset."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat


def describe(path, origin, license_id, model):
    with path.open('rb') as stream:
        before = os.fstat(stream.fileno())
        if not stat.S_ISREG(before.st_mode):
            raise ValueError('Eine reguläre Audiodatei ist erforderlich.')
        digest = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
        after = os.fstat(stream.fileno())
        if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
            raise ValueError('Die Datei wurde während der Prüfung geändert.')
    return {
        'schema_version': 1,
        'filename': path.name,
        'size_bytes': after.st_size,
        'sha256': digest.hexdigest(),
        'origin': origin,
        'license_declared': license_id,
        'model_declared': model,
    }


def main():
    parser = argparse.ArgumentParser(description='Lokaler Herkunftsnachweis für eine Audiodatei')
    parser.add_argument('file', type=Path)
    parser.add_argument('--origin', required=True)
    parser.add_argument('--license', required=True)
    parser.add_argument('--model')
    args = parser.parse_args()
    try:
        if not args.file.is_file():
            raise ValueError('Eine reguläre Audiodatei ist erforderlich.')
        record = describe(args.file, args.origin, args.license, args.model)
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(record, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
