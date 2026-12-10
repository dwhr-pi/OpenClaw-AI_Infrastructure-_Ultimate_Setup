"""Offline tests of the WSL config edit; no sudo, restart or host changes."""
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('prepare_wsl_systemd', ROOT / 'scripts/security/prepare_wsl_systemd.py')
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class WslSystemdConfig(unittest.TestCase):
    def test_existing_sections_and_comments_remain(self):
        source = '[boot]\ncommand=example\nsystemd=false # keep\n\n[user]\ndefault=ubuntu\n'
        expected = source.replace('systemd=false', 'systemd=true')
        self.assertEqual(MODULE.enable_systemd(source), expected)
        self.assertEqual(MODULE.enable_systemd(expected), expected)

    def test_adds_boot_or_setting_without_replacing_other_entries(self):
        self.assertEqual(MODULE.enable_systemd('[user]\ndefault=ubuntu'),
                         '[user]\ndefault=ubuntu\n[boot]\nsystemd=true\n')
        self.assertEqual(MODULE.enable_systemd('[boot]\ncommand=example\n[user]\n'),
                         '[boot]\ncommand=example\nsystemd=true\n[user]\n')

    def test_refuses_ambiguous_config(self):
        for contents in ('[boot]\n[boot]\n', '[boot]\nsystemd=true\nsystemd=false\n',
                         '[boot]\nsystemd=maybe\n'):
            with self.subTest(contents=contents), self.assertRaises(ValueError):
                MODULE.enable_systemd(contents)
