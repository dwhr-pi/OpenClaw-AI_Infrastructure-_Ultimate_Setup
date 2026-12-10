"""Install one reviewed native core component on the local host."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
CONTRACTS = {
    'ollama': ('core_ollama_commit', 'core_go_version', 'core_go_bin'),
    'openclaw': ('core_openclaw_commit', 'core_node_version', 'core_node_bin',
                 'core_pnpm_version', 'core_pnpm_bin'),
}


def check_host(tool=None, experimental=False):
    release = dict(line.split('=', 1) for line in Path('/etc/os-release').read_text().splitlines()
                   if '=' in line and not line.startswith('#'))
    distro = release.get('ID', '').strip('"')
    version = release.get('VERSION_ID', '').strip('"')
    experimental_jammy = tool == 'ollama' and experimental and (distro, version) == ('ubuntu', '22.04')
    if (distro, version) != ('ubuntu', '24.04') and not experimental_jammy:
        raise ValueError(f'Erkannt: {distro} {version}. Für dieses System fehlt eine Abnahme des nativen '
                         'Core-Builds. Ubuntu 24.04 ist die vorgesehene Abnahmeplattform. '
                         'Für Ollama ist Ubuntu 22.04 nach ausdrücklicher Freigabe experimentell möglich. '
                         'Details: docs/P0_B_CORE_SOURCES.md.')
    if Path('/proc/1/comm').read_text().strip() != 'systemd':
        raise ValueError('systemd ist nicht als PID 1 aktiv. Unter WSL2 lässt sich dies unter '
                         'Optionen → 26 für den nächsten Start vorbereiten.')
    return experimental_jammy


def install(tool, experimental=False):
    if os.getuid() == 0:
        raise ValueError('Setup als normaler Benutzer starten.')
    experimental_jammy = check_host(tool, experimental)
    path = Path.home() / '.config/openclaw-core/build.json'
    if (not path.is_file() or path != path.resolve() or path.stat().st_uid != os.getuid()
            or path.stat().st_size > 16384 or path.stat().st_mode & 0o077):
        raise ValueError('Geprüfter privater Buildvertrag fehlt: ' + str(path))
    data = json.loads(path.read_text(encoding='utf-8'))
    fields = CONTRACTS[tool]
    allowed = set().union(*CONTRACTS.values())
    if not isinstance(data, dict) or set(data) - allowed or any(
        not isinstance(data.get(name), str) for name in fields
    ):
        raise ValueError('Der Buildvertrag enthält unbekannte oder fehlende Angaben.')
    for name in fields:
        pattern = (r'(?!0{40}$)[a-f0-9]{40}' if name.endswith('_commit') else
                   r'/(?:usr|opt)/[A-Za-z0-9_./-]+' if name.endswith('_bin') else
                   r'v?[0-9]+\.[0-9]+\.[0-9]+')
        if not re.fullmatch(pattern, data[name]):
            raise ValueError('Ungültige Angabe im Buildvertrag: ' + name)
        if name.endswith('_bin'):
            binary = Path(data[name])
            resolved = binary.resolve()
            if ('..' in binary.parts or not resolved.is_file() or not os.access(resolved, os.X_OK)
                    or not any(resolved.is_relative_to(root) for root in (Path('/usr'), Path('/opt')))
                    or any(p.stat().st_uid != 0 or p.stat().st_mode & 0o022
                           for p in (resolved, *resolved.parents))):
                raise ValueError('Buildwerkzeug fehlt oder liegt außerhalb eines geschützten Pfads: ' + name)
    ansible = shutil.which('ansible-playbook')
    if not ansible:
        raise ValueError('Für den nativen Core-Build fehlt ansible-playbook.')
    import pwd
    values = {name: data[name] for name in fields}
    values.update(core_operator=pwd.getpwuid(os.getuid()).pw_name, core_components=[tool],
                  core_experimental_ubuntu_2204=experimental_jammy,
                  core_start_services=False, core_openclaw_config_reviewed=False)
    env = {name: value for name, value in os.environ.items()
           if name in ('PATH', 'HOME', 'LANG', 'LC_ALL', 'TERM')}
    env['ANSIBLE_CONFIG'] = '/dev/null'
    subprocess.run([ansible, '-i', str(ROOT / 'ansible/core_ai.inventory.example.ini'),
                    str(ROOT / 'ansible/playbooks/core_ai_setup.yml'), '--ask-become-pass',
                    '--extra-vars', json.dumps(values)], cwd=ROOT, env=env, check=True)
    print('Nativer Core-Build und Unit registriert. Das Setup hat keinen Dienst gestartet oder aktiviert.')


if __name__ == '__main__':
    if sys.argv[1:] in (['--check-host'], ['--check-ollama-host']):
        try:
            ollama = sys.argv[1] == '--check-ollama-host'
            if check_host('ollama' if ollama else None, experimental=ollama):
                print('experimental-ubuntu-2204')
        except (ValueError, OSError) as error:
            sys.exit(str(error))
        sys.exit(0)
    if sys.argv[1:] not in (['ollama'], ['openclaw'], ['ollama', '--experimental-ubuntu-2204']):
        sys.exit('Nur Ollama oder OpenClaw als lokale Core-Komponente wählen.')
    try:
        install(sys.argv[1], experimental=len(sys.argv) == 3)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        sys.exit('Core-Installation abgebrochen: ' + str(error))
