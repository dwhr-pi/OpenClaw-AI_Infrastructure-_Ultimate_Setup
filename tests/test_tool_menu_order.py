"""Check menu ordering with native Bash, without starting the installer or WSL."""
from pathlib import Path
import importlib.util
import io
import contextlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = "C:/Program Files/Git/bin/bash.exe" if sys.platform == "win32" else shutil.which("bash")
SPEC = importlib.util.spec_from_file_location('menu_order_fixture', ROOT / 'scripts/helpers/tool_menu_order.py')
ordering = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(ordering)


def menu_order(names):
    core = ('Ollama', 'OpenClaw', 'Ruflo')
    return [key for key in core if key in names] + sorted(
        (key for key in names if key not in core), key=str.casefold)


class MenuOrderUnit(unittest.TestCase):
    def test_actual_baseline_is_unique_and_unlisted_keys_stay_at_the_end(self):
        path = ROOT / 'config/tool_menu_sorted_baseline.txt'
        baseline = ordering.read_baseline(path)
        lines = [line for line in path.read_text().splitlines() if line and not line.startswith('#')]
        self.assertEqual(lines, sorted(set(lines), key=str.upper))
        self.assertGreater(len(baseline), 250)
        keys = ['Ollama', 'OpenClaw', 'Ruflo', 'AAA_Future', 'Zotero', 'Traefik', 'Act', 'Next_Future']
        expected = ['Ollama', 'OpenClaw', 'Ruflo', 'Act', 'Traefik', 'Zotero', 'AAA_Future', 'Next_Future']
        self.assertEqual(ordering.ordered(keys, baseline), expected)
        self.assertEqual(ordering.ordered(expected, baseline), expected)

    def test_versioned_additions_keep_order_across_registration_changes(self):
        baseline = {'Act', 'Zotero'}
        additions = ['Z_New', 'A_New']
        keys = ['A_New', 'Ruflo', 'Act', 'Zotero', 'Z_New', 'Ollama', 'OpenClaw']
        expected = ['Ollama', 'OpenClaw', 'Ruflo', 'Act', 'Zotero', 'Z_New', 'A_New']
        self.assertEqual(ordering.ordered(keys, baseline, additions), expected)
        self.assertEqual(ordering.ordered(keys[::-1], baseline, additions), expected)
        self.assertEqual(ordering.ordered(keys + ['AAA_Unlisted'], baseline, additions),
                         expected[:-2] + ['AAA_Unlisted'] + expected[-2:])
        with self.assertRaises(ValueError):
            ordering.ordered(keys, baseline, ['Act'])

    def test_bad_input_is_not_executed_or_echoed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'baseline.txt'
            for value in ('Act\nAct\n', '$(synthetic-canary)\n', '# empty\n', 'a' * 65537):
                path.write_text(value)
                out, err = io.StringIO(), io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
                    self.assertEqual(ordering.main(['--baseline', str(path), '--', 'Act']), 1)
                self.assertEqual(out.getvalue(), '')
                self.assertNotIn('synthetic-canary', err.getvalue())


@unittest.skipUnless(BASH and Path(BASH).is_file(), "Native Bash unavailable")
class ToolMenuOrderTests(unittest.TestCase):
    def run_sort(self, names, baseline_root=ROOT, preamble='', expect_failure=False):
        setup = (ROOT / "setup_ultimate.sh").read_text(encoding="utf-8")
        function = re.search(r"^sort_tool_menu_keys\(\) \{\n.*?^\}", setup, re.M | re.S).group()
        command = function + '\nINSTALL_DIR=' + shlex.quote(str(ROOT))
        command += '\npython3() { ' + shlex.quote(sys.executable) + ' "$@"; }\n'
        command += "\nTOOL_KEYS=(" + " ".join(map(shlex.quote, names)) + ")\n" + preamble + '\n'
        call = 'sort_tool_menu_keys ' + shlex.quote(str(baseline_root / 'config/tool_menu_sorted_baseline.txt'))
        command += ('if ' + call + '; then exit 99; fi\n' if expect_failure
                    else call + ' || exit $?\n')
        command += "if ((${#TOOL_KEYS[@]})); then printf '%s\\n' \"${TOOL_KEYS[@]}\"; fi"
        result = subprocess.run([BASH, "--noprofile", "--norc", "-c", command],
                                cwd=ROOT, capture_output=True, text=True, check=True, timeout=30,
                                env={key: value for key, value in os.environ.items()
                                     if key not in ('BASH_ENV', 'ENV', 'SHELLOPTS', 'BASHOPTS')})
        return result.stdout.splitlines()

    def test_all_registered_tools_are_sorted_without_losing_entries(self):
        setup = (ROOT / "setup_ultimate.sh").read_text(encoding="utf-8")
        names = []
        for array in re.findall(r"^TOOL_KEYS\+?=\(([^\n]*)\)", setup, re.M):
            names.extend(shlex.split(array))
        audio_tools = re.search(r'^for audio_tool in (.+); do$', setup, re.M).group(1)
        names.extend(name for name in shlex.split(audio_tools) if name not in names)
        native = (ROOT / 'scripts/helpers/native_github_menu.sh').read_text(encoding='utf-8')
        for array in re.findall(r'^NATIVE_GITHUB_TOOL_KEYS\+?=\(([^\n]*)\)', native, re.M):
            for name in shlex.split(array):
                if name not in names:
                    names.append(name)
        baseline = ordering.read_baseline(ROOT / 'config/tool_menu_sorted_baseline.txt')
        additions = ordering.read_catalog(ROOT / 'config/tool_menu_additions.txt', allow_empty=True)
        self.assertEqual(set(names), baseline | (set(additions) & set(names)) | set(ordering.CORE))
        result = self.run_sort(names)
        existing_names = [name for name in names if name not in additions]
        self.assertEqual(result, menu_order(existing_names) + [key for key in additions if key in names])
        self.assertCountEqual(result, names)
        self.assertGreater(len(result), 250)
        self.assertIn("ACE_Step_15", result)
        self.assertIn("Act", result)
        self.assertIn("YouTube_Agent_Skill", result)
        self.assertEqual(len(result), len(set(result)))
        self.assertIn("Hermes_Agent_Jarvis", result)
        self.assertLess(result.index("Gradio"), result.index("Qwen_Desktop_Build"))
        self.assertEqual(self.run_sort(result), result)
        menu = setup.split("show_tool_management_menu() {", 1)[1]
        self.assertLess(menu.index("sort_tool_menu_keys"), menu.index('for tool_key in "${TOOL_KEYS[@]}"'))

    def test_future_tools_and_case_insensitive_order(self):
        names = ["Ollama", "OpenClaw", "Ruflo", "Zotero", "Act", "dbt", "cAdvisor", "Aegisub"]
        expected = menu_order(names)
        self.assertEqual(self.run_sort(names), expected)
        self.assertEqual(self.run_sort(expected), expected)
        self.assertEqual(self.run_sort(["Ollama"]), ["Ollama"])
        self.assertEqual(self.run_sort([]), [])
        future = ['AAA_Future_Tool', 'New_Experimental_Tool', 'ZZZ_Future_Tool']
        mixed = names[:3] + [future[0], 'Zotero', future[1], 'Act', future[2], 'dbt']
        result = ['Ollama', 'OpenClaw', 'Ruflo', 'Act', 'dbt', 'Zotero'] + future
        self.assertEqual(self.run_sort(mixed), result)
        self.assertEqual(self.run_sort(result), result)

    def test_formerly_appended_tools_join_the_alphabetical_list(self):
        names = ["Ollama", "OpenClaw", "Ruflo", "Zotero", "Qwen_Desktop_Build",
                 "Audacity", "Act", "Concat", "Gradio", "AI_ContentMultiplier",
                 "GitOps_Bootstrap", "Kubeseal", "Traefik"]
        self.assertEqual(self.run_sort(names), menu_order(names))

    def test_browser_and_study_tools_join_a_z_after_separator(self):
        tail = ['Comet', 'BrowserOS', 'BrowserOS_Study', 'Enki_Browser', 'Enki_Browser_Study', 'Qwen_Desktop_Study', 'Browser_Use', 'Perplexity_MCP',
                'Perplexity_Python', 'Perplexity_Node', 'Perplexity_API_Cookbook']
        names = ['Ollama', 'OpenClaw', 'Ruflo', 'Zotero', 'Act'] + tail
        self.assertEqual(self.run_sort(names), menu_order(names))

    def test_core_tools_stay_first(self):
        names = ['Ruflo', 'Zotero', 'OpenClaw', 'BrowserOS', 'Ollama', 'Act']
        self.assertEqual(self.run_sort(names), menu_order(names))

    def test_missing_invalid_or_duplicate_baseline_keeps_all_entries(self):
        names = ['Ollama', 'Zotero', 'Act', 'AAA_Future_Tool']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'config').mkdir()
            path = root / 'config/tool_menu_sorted_baseline.txt'
            self.assertEqual(self.run_sort(names, root, expect_failure=True), names)
            for text in ('Act\nAct\n', '$(exit 99)\n', '# empty baseline\n'):
                path.write_text(text)
                self.assertEqual(self.run_sort(names, root, expect_failure=True), names)

    def test_crlf_and_unterminated_baseline_and_failed_sort(self):
        names = ['Ollama', 'AAA_Future_Tool', 'Zotero', 'Act']
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'config').mkdir()
            (root / 'config/tool_menu_sorted_baseline.txt').write_bytes(b'Act\r\nZotero')
            self.assertEqual(self.run_sort(names, root), ['Ollama', 'Act', 'Zotero', 'AAA_Future_Tool'])
        self.assertEqual(self.run_sort(names, preamble='python3() { return 17; }', expect_failure=True), names)

    def test_duplicate_menu_key_does_not_change_selection(self):
        names = ['Ollama', 'Act', 'Zotero', 'Act']
        self.assertEqual(self.run_sort(names, expect_failure=True), names)


if __name__ == "__main__":
    unittest.main()
