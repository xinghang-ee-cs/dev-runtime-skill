import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/project-environment/scripts/snapshot.py"
spec = importlib.util.spec_from_file_location("snapshot", SCRIPT)
snapshot = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snapshot)


class ProjectEnvironmentTests(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()

    def test_local_without_ssh(self):
        with patch.object(snapshot, "remote_facts") as remote:
            path = snapshot.write_snapshot(self.root)
            remote.assert_not_called()
        self.assertEqual(path.as_posix(), ".runtime/project-environment/local.json")
        self.assertEqual((self.root / ".runtime/.gitignore").read_text().strip(), "*")
        data = json.loads((self.root / path).read_bytes())
        self.assertEqual(data["source"], "local")
        self.assertTrue(data["facts"]["system"])
        self.assertGreaterEqual(data["facts"]["project_free_kib"], 0)

    @patch.object(snapshot.subprocess, "run")
    def test_filtered_isolated_snapshots_and_failed_refresh(self, run):
        run.return_value.stdout = """system=Linux
arch=x86_64
kernel=6.1
cores=8
memory_kib=2048
root_free_kib=1234
extra=private-output
"""
        path = self.root / snapshot.write_snapshot(self.root, "prod", "trusted-host")
        self.assertEqual(path.name, "prod.json")
        self.assertIn("-oStrictHostKeyChecking=yes", run.call_args.args[0])
        self.assertEqual(run.call_args.kwargs["input"], snapshot.LINUX_QUERY)
        original = path.read_bytes()
        self.assertNotIn(b"private-output", original)
        self.assertNotIn(b"trusted-host", original)
        self.assertEqual(json.loads(original)["facts"]["cores"], 8)
        snapshot.write_snapshot(self.root, "stage", "second-host")
        run.return_value.stdout = "system=Linux"
        with self.assertRaises(ValueError):
            snapshot.write_snapshot(self.root, "prod", "trusted-host")
        run.side_effect = subprocess.TimeoutExpired("ssh", 25)
        with self.assertRaises(subprocess.TimeoutExpired):
            snapshot.write_snapshot(self.root, "prod", "trusted-host")
        self.assertEqual(path.read_bytes(), original)

    @patch.object(snapshot.subprocess, "run")
    def test_reject_unsafe_inputs_before_connection(self, run):
        for target, alias in (("../outside", "host"), ("local", "host"), ("prod", "-v"),
                              ("prod", "host; id"), ("prod", None), (None, "host")):
            with self.subTest(target=target, alias=alias), self.assertRaises(ValueError):
                snapshot.write_snapshot(self.root, target, alias)
        run.assert_not_called()
