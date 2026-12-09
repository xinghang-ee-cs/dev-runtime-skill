from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class ChannelPackages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.scratch.cleanup)
        cls.output = Path(cls.scratch.name)
        subprocess.run([sys.executable, str(ROOT / "scripts/build-channel-packages.py"),
                        "--output", str(cls.output)], check=True)
        cls.kit = cls.output / "kit"
        with ZipFile(cls.output / "runtime-skills-install.zip") as archive:
            archive.extractall(cls.kit)
        cls.manifest = json.loads((cls.kit / "skills-manifest.json").read_bytes())

    def test_all_routes_ship_the_same_complete_skills(self):
        with ZipFile(self.output / "runtime-skills-openai.zip") as plugin, \
             ZipFile(self.output / "runtime-skills-workbuddy.zip") as buddy:
            info = json.loads(plugin.read("plugin.json"))
            self.assertEqual(info["version"], self.manifest["release_version"])
            for name, record in self.manifest["skills"].items():
                src = ROOT / record["path"]
                for path in src.rglob("*"):
                    if not path.is_file() or "__pycache__" in path.parts or path.name == ".DS_Store":
                        continue
                    rel = path.relative_to(src).as_posix()
                    member = f"skills/{name}/{rel}"
                    self.assertEqual(plugin.read(member), path.read_bytes())
                    self.assertEqual((self.kit / "plugins/runtime-skills" / member).read_bytes(), path.read_bytes())
                    resource = "governance.md" if rel == "SKILL.md" else rel
                    self.assertEqual(buddy.read(f"runtime-skills/references/{name}/{resource}"), path.read_bytes())
            self.assertEqual([p for p in buddy.namelist() if p.endswith("/SKILL.md")], ["runtime-skills/SKILL.md"])
        for line in (self.output / "SHA256SUMS").read_text().splitlines():
            digest, name = line.split("  ")
            self.assertEqual(hashlib.sha256((self.output / name).read_bytes()).hexdigest(), digest)

    def invoke(self, channel, *args):
        return subprocess.run([sys.executable, str(self.kit / "install.py"), channel, *args,
                               "--source", str(ROOT)], capture_output=True)

    def test_install_verify_and_preserve_existing_project(self):
        project = self.output / "shared-project"
        project.mkdir()
        for agent in ("dsh", "workbuddy"):
            result = self.invoke(agent, "--project", str(project))
            self.assertEqual(result.returncode, 0, result.stderr)
        lock = json.loads((project / "runtime-skills.lock.json").read_bytes())
        for name in self.manifest["skills"]:
            self.assertEqual(set(lock["skills"][name]["destinations"]),
                             {f".agents/skills/{name}", f".codebuddy/skills/{name}"})
        entry = project / ".codebuddy/skills/ai-code-inspection/SKILL.md"
        entry.write_text("local edits", encoding="utf-8")
        self.assertNotEqual(self.invoke("workbuddy", "--project", str(project)).returncode, 0)
        self.assertEqual(entry.read_text(), "local edits")

    def test_doubao_requires_active_skill_root(self):
        workspace = self.output / "workspace"
        workspace.mkdir()
        root = workspace / ".user_skills"
        self.assertNotEqual(self.invoke("doubao", "--skills-root", str(root)).returncode, 0)
        self.assertFalse(root.exists())
        root.mkdir()
        result = self.invoke("doubao", "--skills-root", str(root))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((root / "planning-layer-runtime/SKILL.md").is_file())
