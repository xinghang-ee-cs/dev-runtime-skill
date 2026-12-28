from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
import runpy
from unittest.mock import patch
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

    def test_independent_skill_install(self):
        for name in ("user-interaction-profile", "planning-layer-runtime", "project-environment", "ui-ux-implementation"):
            with self.subTest(skill=name), tempfile.TemporaryDirectory() as temp:
                project = Path(temp)
                legacy = project / ".runtime/planning-layer-runtime/user-profile.yaml"
                legacy.parent.mkdir(parents=True)
                legacy.write_bytes(b"preferences: []")
                subprocess.run([sys.executable, str(ROOT / "scripts/runtime-skills.py"),
                                "install", "--source", str(ROOT), "--project", temp,
                                "--skill", name, "--destination", ".agents/skills"], check=True)
                lock = json.loads((project / "runtime-skills.lock.json").read_bytes())
                self.assertEqual(set(lock["skills"]), {name})
                self.assertTrue((project / ".agents/skills" / name / "SKILL.md").is_file())
                self.assertFalse((project / ".runtime/user-interaction-profile").exists())
                self.assertEqual(legacy.read_bytes(), b"preferences: []")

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

    def test_ui_contract_across_packaged_agents(self):
        with tempfile.TemporaryDirectory(prefix="UI assets ") as temp:
            root = Path(temp)
            with ZipFile(self.output / "runtime-skills-workbuddy.zip") as buddy:
                buddy.extractall(root)
            for skill in (self.kit / "plugins/runtime-skills/skills/ui-ux-implementation",
                          root / "runtime-skills/references/ui-ux-implementation"):
                with self.subTest(package=skill):
                    example = (skill / "references/12-planning-ui-ux-execution-example.md").read_text(encoding="utf-8")
                    doc = root / "页面 交接.md"
                    command = [sys.executable, "-X", "utf8", str(skill / "scripts/validate_ui_ux_contract.py"),
                               "--design-doc", str(doc), "--task-doc", str(doc), "--handoff", str(doc)]
                    for source in ("user_provided", "user_generated", "agent_generated", "external_reference"):
                        body = example.replace("source: user_generated", f"source: {source}")
                        doc.write_text(body, encoding="utf-8-sig")
                        result = subprocess.run(command, cwd=root, capture_output=True)
                        self.assertEqual(result.returncode, 0, result.stderr)
                    for original, replacement, error in (
                        ("user_confirmation_ref: CONFIRM-UI-20260822-01", "user_confirmation_ref:", b"user_confirmation_ref"),
                        ("asset_status: visual_confirmed", "asset_status: review_pending", b"visual_confirmed"),
                        ("image_sequence: 2", "image_sequence: 1", b"duplicate image_sequence"),
                        ("source: user_generated", "source: auto_approved", b"unsupported asset source"),
                    ):
                        self.assertIn(original, example)
                        doc.write_text(example.replace(original, replacement), encoding="utf-8")
                        result = subprocess.run(command, cwd=root, capture_output=True)
                        self.assertNotEqual(result.returncode, 0)
                        self.assertIn(error, result.stderr)

    def test_preview_kit_selects_matching_release(self):
        installer = runpy.run_path(str(self.kit / "install.py"))
        with tempfile.TemporaryDirectory() as project, patch.object(subprocess, "run") as run:
            with patch.object(sys, "argv", ["install.py", "dsh", "--project", project]):
                installer["main"]()
            command = run.call_args_list[0].args[0]
            self.assertEqual(command[command.index("--channel") + 1], "prerelease")
            self.assertEqual(command[command.index("--release") + 1], "v" + self.manifest["release_version"])
            self.assertEqual({command[i + 1] for i, arg in enumerate(command) if arg == "--skill"},
                             set(self.manifest["skills"]))
        guide = (self.kit / "INSTALL.md").read_text(encoding="utf-8")
        for name in ("install", "openai", "workbuddy"):
            self.assertIn(f"/download/v{self.manifest['release_version']}/runtime-skills-{name}.zip", guide)

    def test_user_is_default_even_for_directory_clients(self):
        installer = runpy.run_path(str(self.kit / "install.py"))
        for agent in ([], ["dsh"], ["workbuddy"]):
            with self.subTest(agent=agent), patch.object(Path, "home", return_value=self.output), \
                    patch.object(subprocess, "run") as run, patch.object(sys, "argv", ["install.py", *agent]):
                installer["main"]()
                command = run.call_args_list[0].args[0]
                self.assertNotIn("--project", command)
                self.assertNotIn("--destination", command)
                self.assertIn(str(self.output / ".agents"), run.call_args_list[1].args[0])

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
        self.assertEqual(lock["policy"]["channel"], "prerelease")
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
