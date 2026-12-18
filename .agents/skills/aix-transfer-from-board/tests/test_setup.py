import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = [
    SKILL / "scripts" / "setup.py",
    SKILL.parent / "aix-transfer-to-board" / "scripts" / "setup.py",
]


class SetupTests(unittest.TestCase):
    def run_setup(self, root, source):
        destination = root / ".agents" / "skills" / source.parents[1].name / "scripts"
        destination.mkdir(parents=True, exist_ok=True)
        script = destination / "setup.py"
        shutil.copyfile(source, script)
        return subprocess.run(
            [sys.executable, str(script)], cwd=root, capture_output=True, text=True
        )

    def test_both_copies_initialize_shared_prerequisites_and_report_manual_steps(self):
        self.assertEqual(SCRIPTS[0].read_bytes(), SCRIPTS[1].read_bytes())
        for script in SCRIPTS:
            with self.subTest(script=script), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                result = self.run_setup(root, script)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertTrue((root / "data_output").is_dir())
                config = root / "configs" / "transfer-from-board.config.json"
                self.assertEqual(json.loads(config.read_text()), {
                    "boards": [], "output": {"library_path": "data_output"}
                })
                self.assertFalse((root / "configs" / "transfer-from-board.slice-state.json").exists())
                self.assertIn("nome e URL", result.stdout)
                self.assertIn("sessão Slice", result.stdout)

    def test_repeated_setup_preserves_configuration_and_session(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(self.run_setup(root, SCRIPTS[0]).returncode, 0)
            config = root / "configs" / "transfer-from-board.config.json"
            state = root / "configs" / "transfer-from-board.slice-state.json"
            config_content = '{"boards":[{"name":"board","url":"https://example.test","enabled":true}]}'
            config.write_text(config_content)
            state.write_text('{"cookies":[],"origins":[]}')
            result = self.run_setup(root, SCRIPTS[1])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(config.read_text(), config_content)
            self.assertEqual(state.read_text(), '{"cookies":[],"origins":[]}')
            self.assertNotIn("Informe nome e URL", result.stdout)
            self.assertIn("validade da sessão", result.stdout)

    def test_invalid_existing_configuration_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "configs").mkdir()
            config = root / "configs" / "transfer-from-board.config.json"
            config.write_text("{invalid")
            result = self.run_setup(root, SCRIPTS[0])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Erro no setup", result.stderr)
            self.assertEqual(config.read_text(), "{invalid")

    def test_invalid_session_is_reported_without_replacement(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(self.run_setup(root, SCRIPTS[0]).returncode, 0)
            state = root / "configs" / "transfer-from-board.slice-state.json"
            state.write_text("{}")
            result = self.run_setup(root, SCRIPTS[1])
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("estado de sessão inválido", result.stdout)
            self.assertEqual(state.read_text(), "{}")

    def test_directory_conflict_stops_setup_without_replacing_it(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "configs").write_text("keep")
            result = self.run_setup(root, SCRIPTS[1])
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("Erro no setup", result.stderr)
            self.assertEqual((root / "configs").read_text(), "keep")


if __name__ == "__main__":
    unittest.main()
