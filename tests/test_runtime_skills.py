from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from unittest.mock import patch
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPOSITORY_ROOT / "scripts/runtime-skills.py"


def load_runtime_module():
    spec = importlib.util.spec_from_file_location("runtime_skills_test", SCRIPT)
    if spec is None or spec.loader is None:
        raise RuntimeError("Unable to load runtime-skills.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


runtime = load_runtime_module()


class RuntimeSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.source = self.root / "source"
        self.project = self.root / "project"
        (self.source / "scripts").mkdir(parents=True)
        shutil.copy2(SCRIPT, self.source / "scripts/runtime-skills.py")
        self.write_source("0.1.0", "first\n")

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def write_source(self, version: str, content: str) -> None:
        skill = self.source / "skills/example-skill"
        skill.mkdir(parents=True, exist_ok=True)
        (skill / "SKILL.md").write_text(
            "---\nname: example-skill\ndescription: Test fixture.\n---\n\n" + content,
            encoding="utf-8",
        )
        manifest = {
            "schema_version": 1,
            "release_version": "0.1.0",
            "repository": {
                "url": "https://github.com/example/runtime-skills",
                "channel": "stable",
            },
            "tool": {"version": runtime.TOOL_VERSION, "path": "scripts/runtime-skills.py"},
            "skills": {
                "example-skill": {
                    "version": version,
                    "path": "skills/example-skill",
                }
            },
        }
        (self.source / "skills-manifest.json").write_text(
            json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
        )

    def install(self) -> int:
        return runtime.main(
            [
                "install",
                "--source",
                str(self.source),
                "--project",
                str(self.project),
                "--skill",
                "example-skill",
                "--destination",
                ".agents/skills",
                "--destination",
                ".claude/skills",
            ]
        )

    def test_install_and_verify_multiple_destinations(self) -> None:
        self.assertEqual(self.install(), 0)
        self.assertTrue((self.project / "runtime-skills.lock.json").is_file())
        self.assertTrue(
            (self.project / ".agents/skills/example-skill/SKILL.md").is_file()
        )
        self.assertTrue(
            (self.project / ".claude/skills/example-skill/SKILL.md").is_file()
        )
        self.assertTrue(
            (self.project / ".runtime-skills/runtime-skills.py").is_file()
        )
        self.assertEqual(runtime.main(["verify", "--project", str(self.project)]), 0)

    def test_default_install_is_one_user_copy_and_updates_outside_projects(self):
        with patch.object(Path, "home", return_value=self.root):
            personal = self.root / ".agents"
            self.assertEqual(runtime.main(["install", "--source", str(self.source)]), 0)
            self.assertTrue((personal / "skills/example-skill/SKILL.md").is_file())
            self.assertFalse((personal / ".gitignore").exists())
            self.assertEqual(runtime.main(["verify"]), 0)
            self.write_source("0.1.1", "patch\n")
            self.assertEqual(runtime.main(["sync", "--source", str(self.source)]), 0)
            for name in ("project", "second"):
                project = self.root / name
                project.mkdir()
                self.assertEqual(runtime.main(["init-project", "--project", str(project)]), 0)
                self.assertEqual({p.name for p in project.iterdir()}, {".gitignore"})
            self.assertEqual(runtime.load_lock(personal)["skills"]["example-skill"]["version"], "0.1.1")
            self.assertNotEqual(runtime.main(["uninstall-project", "--project", str(personal), "--apply"]), 0)
            self.assertEqual(runtime.main(["verify"]), 0)

    def test_two_projects_share_skills_but_keep_phase_details_private(self):
        with patch.object(Path, "home", return_value=self.root):
            self.assertEqual(runtime.main(["install", "--source", str(self.source)]), 0)
            second = self.root / "other"
            for project in (self.project, second):
                project.mkdir()
                self.assertEqual(runtime.main(["pin", "--project", str(project), "--reason", "private phase"]), 0)
                self.assertTrue((project / ".runtime/runtime-skills/phase-pin.json").is_file())
                self.assertFalse((project / runtime.LOCK_NAME).exists())
            personal = self.root / ".agents"
            self.assertNotIn("private phase", (personal / runtime.LOCK_NAME).read_text())
            self.assertEqual(self.command("unpin"), 0)
            self.assertTrue(runtime.load_lock(personal)["phase_pin"]["active"])
            self.write_source("0.1.1", "new\n")
            self.assertEqual(runtime.main(["sync", "--source", str(self.source)]), 0)
            self.assertEqual(runtime.load_lock(personal)["skills"]["example-skill"]["version"], "0.1.0")
            self.assertEqual(runtime.main(["unpin", "--project", str(second)]), 0)
            self.assertEqual(runtime.main(["sync", "--source", str(self.source)]), 0)
            self.assertEqual(runtime.load_lock(personal)["skills"]["example-skill"]["version"], "0.1.1")

    def test_older_release_keeps_user_aware_tool(self):
        bundle = self.published("1.2.0", channel="stable")
        bundle.manifest["tool"]["version"] = "0.1.1"
        (self.source / "scripts/runtime-skills.py").write_bytes(b"# legacy script")
        with patch.object(Path, "home", return_value=self.root), patch.object(runtime, "remote_source", return_value=bundle):
            self.assertEqual(runtime.main(["install"]), 0)
            self.assertEqual(runtime.main(["sync"]), 0)
            self.assertEqual(runtime.main(["verify"]), 0)
            personal = self.root / ".agents"
            self.assertEqual((personal / runtime.INSTALLED_TOOL_PATH).read_bytes(), SCRIPT.read_bytes())
            self.assertEqual(runtime.load_lock(personal)["source"]["release"], "v1.2.0")

    def test_git_ignores_only_generated_paths_and_preserves_existing_rules(self):
        self.project.mkdir()
        def git(*args):
            return subprocess.run(["git", "-C", str(self.project), *args], capture_output=True, check=True).stdout
        git("init")
        exclude = self.project / ".git/info/exclude"
        exclude.write_bytes(b"# original\r\n/my-local-file")
        ignore = self.project / ".gitignore"
        ignore.write_bytes(b"# shared rules\n")
        self.assertEqual(self.install(), 0)
        artifact = "docs/phase [1]/report.md"
        self.assertEqual(self.command("init-project", "--artifact", artifact), 0)
        before = exclude.read_bytes()
        self.assertTrue(before.startswith(b"# original\r\n/my-local-file\r\n"))
        self.assertEqual(self.command("init-project", "--artifact", artifact), 0)
        self.assertEqual(self.command("init-project", "--artifact", "../outside"), 1)
        self.assertEqual(self.command("init-project", "--artifact", "file\n*"), 1)
        self.assertEqual(exclude.read_bytes(), before)
        self.assertEqual(ignore.read_bytes(), b"# shared rules\n")
        for name in (artifact, ".runtime/report.md", "docs/phase 1/report.md", "src/main.py",
                     ".agents/skills/unrelated/SKILL.md"):
            path = self.project / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.touch()
        visible = git("ls-files", "--others", "--exclude-standard").decode().splitlines()
        self.assertEqual(set(visible), {".gitignore", "src/main.py", "docs/phase 1/report.md",
                                        ".agents/skills/unrelated/SKILL.md"})

    def test_project_uninstall_preview_apply_and_repeat_preserve_resources(self):
        self.assertEqual(self.install(), 0)
        keep = ["AGENTS.md", "src/app.py", ".runtime/project-environment/local.json",
                "planning/phase/bugfixes/report.md", "tests/evidence.json", ".runtime-skills/notes.md",
                ".agents/skills/other/SKILL.md", ".agents/skills/example-skill/__pycache__/local.bin"]
        for relative in keep:
            path = self.project / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(b"project data")
        before = runtime.file_inventory(self.project)
        self.assertEqual(self.command("uninstall-project"), 0)
        self.assertEqual(runtime.file_inventory(self.project), before)
        self.assertEqual(self.command("uninstall-project", "--apply"), 0)
        self.assertEqual(self.command("uninstall-project", "--apply"), 0)
        for relative in keep:
            self.assertEqual((self.project / relative).read_bytes(), b"project data")
        for relative in (runtime.LOCK_NAME, runtime.INSTALLED_TOOL_PATH, ".claude/skills/example-skill",
                         ".agents/skills/example-skill/SKILL.md"):
            self.assertFalse((self.project / relative).exists())

    def test_project_uninstall_refuses_drift_pin_and_redirected_destinations(self):
        self.assertEqual(self.install(), 0)
        def blocked():
            before = runtime.file_inventory(self.project)
            self.assertEqual(self.command("uninstall-project", "--apply"), 1)
            self.assertEqual(runtime.file_inventory(self.project), before)
        self.command("pin", "--reason", "busy")
        blocked()
        self.command("unpin")
        entry = self.project / ".claude/skills/example-skill/SKILL.md"
        old = entry.read_bytes()
        entry.write_bytes(b"local change")
        blocked()
        entry.write_bytes(old)
        lock = runtime.load_lock(self.project)
        lock["skills"]["example-skill"]["destinations"] = ["src/example-skill"]
        runtime.write_json_atomic(self.project / runtime.LOCK_NAME, lock)
        blocked()

    def test_failed_uninstall_restores_moved_files(self):
        self.assertEqual(self.install(), 0)
        before = runtime.file_inventory(self.project)
        replace = runtime.os.replace
        def fail_on_tool(path, destination):
            if path == self.project / runtime.INSTALLED_TOOL_PATH:
                raise PermissionError("busy")
            replace(path, destination)
        with patch.object(runtime.os, "replace", side_effect=fail_on_tool):
            self.assertEqual(self.command("uninstall-project", "--apply"), 1)
        self.assertEqual(runtime.file_inventory(self.project), before)

    def test_install_omits_files_excluded_from_the_managed_hash(self) -> None:
        skill = self.source / "skills/example-skill"
        (skill / "__pycache__").mkdir()
        (skill / "__pycache__/generated.pyc").write_bytes(b"cache")
        (skill / ".DS_Store").write_bytes(b"metadata")

        self.assertEqual(self.install(), 0)
        for root in (".agents/skills", ".claude/skills"):
            installed = self.project / root / "example-skill"
            self.assertFalse((installed / "__pycache__").exists())
            self.assertFalse((installed / ".DS_Store").exists())
        self.assertEqual(runtime.main(["verify", "--project", str(self.project)]), 0)

    def test_current_repository_bundle_installs_and_verifies(self) -> None:
        actual_project = self.root / "actual-project"
        manifest = json.loads(
            (REPOSITORY_ROOT / "skills-manifest.json").read_text(encoding="utf-8")
        )
        arguments = [
            "install",
            "--source",
            str(REPOSITORY_ROOT),
            "--project",
            str(actual_project),
            "--destination",
            ".agents/skills",
        ]
        for name in manifest["skills"]:
            arguments.extend(["--skill", name])
        self.assertEqual(runtime.main(arguments), 0)
        self.assertEqual(
            runtime.main(["verify", "--project", str(actual_project)]), 0
        )

    def test_verify_detects_local_drift(self) -> None:
        self.assertEqual(self.install(), 0)
        installed = self.project / ".agents/skills/example-skill/SKILL.md"
        installed.write_text(installed.read_text(encoding="utf-8") + "changed\n", encoding="utf-8")
        self.assertEqual(runtime.main(["verify", "--project", str(self.project)]), 2)

    def test_unmanaged_existing_copy_requires_explicit_adoption(self) -> None:
        destination = self.project / ".agents/skills/example-skill"
        destination.mkdir(parents=True)
        (destination / "SKILL.md").write_text("old unmanaged copy\n", encoding="utf-8")
        self.assertEqual(self.install(), 1)
        self.assertFalse((self.project / "runtime-skills.lock.json").exists())

        result = runtime.main(
            [
                "install",
                "--source",
                str(self.source),
                "--project",
                str(self.project),
                "--skill",
                "example-skill",
                "--destination",
                ".agents/skills",
                "--destination",
                ".claude/skills",
                "--overwrite-local-changes",
            ]
        )
        self.assertEqual(result, 0)
        self.assertEqual(runtime.main(["verify", "--project", str(self.project)]), 0)

    def test_patch_update_updates_every_destination(self) -> None:
        self.assertEqual(self.install(), 0)
        self.write_source("0.1.1", "second\n")
        result = runtime.main(
            [
                "update",
                "--source",
                str(self.source),
                "--project",
                str(self.project),
                "--allow",
                "patch",
            ]
        )
        self.assertEqual(result, 0)
        for root in (".agents/skills", ".claude/skills"):
            content = (self.project / root / "example-skill/SKILL.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("second", content)
        lock = json.loads(
            (self.project / "runtime-skills.lock.json").read_text(encoding="utf-8")
        )
        self.assertEqual(lock["skills"]["example-skill"]["version"], "0.1.1")
        self.assertEqual(runtime.main(["verify", "--project", str(self.project)]), 0)

    def test_sync_automatically_applies_patch_from_selected_source(self) -> None:
        self.assertEqual(self.install(), 0)
        self.write_source("0.1.1", "second\n")
        result = runtime.main(
            [
                "sync",
                "--source",
                str(self.source),
                "--project",
                str(self.project),
            ]
        )
        self.assertEqual(result, 0)
        content = (
            self.project / ".agents/skills/example-skill/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("second", content)

    def test_preview_sync_keeps_new_skills_when_latest_is_older(self) -> None:
        self.assertEqual(self.install(), 0)
        path = self.project / "runtime-skills.lock.json"
        lock = json.loads(path.read_bytes())
        lock["source"]["release"] = "v1.4.0"
        path.write_text(json.dumps(lock), encoding="utf-8")
        before = path.read_bytes()
        bundle = runtime.local_source(self.source)
        bundle.manifest.update(release_version="1.2.0", skills={})
        with patch.object(runtime, "remote_source", return_value=bundle):
            self.assertEqual(runtime.main(["sync", "--project", str(self.project)]), 0)
            self.assertEqual(runtime.main(["status", "--project", str(self.project), "--check-remote"]), 0)
            self.assertNotEqual(runtime.main(["update", "--project", str(self.project), "--release", "v1.2.0"]), 0)
        self.assertEqual(path.read_bytes(), before)

    def command(self, action, *args):
        return runtime.main([action, "--project", str(self.project), *args])

    def published(self, version, channel="prerelease", skill="0.1.0"):
        self.write_source(skill, f"revision {version}\n")
        bundle = runtime.local_source(self.source)
        bundle.manifest["release_version"] = version
        bundle.ref = "v" + version
        bundle.channel = channel
        return bundle

    def test_preview_selection_across_pages_and_exact_tag_download(self):
        def release(tag, pre=True, draft=False):
            return dict(tag_name=tag, prerelease=pre, draft=draft, zipball_url="archive")

        def fetch(url, expected=dict):
            if url.endswith("&page=1"):
                return [release("v2.0.9")] * 97 + [
                    release("v4.0.0", False), release("v3.0.0", draft=True), release("v2.2.0-rc1")]
            if url.endswith("&page=2"):
                return [release("v2.0.10")]
            if url.endswith("/tags/v2.0.10"):
                return release("v2.0.10")
            self.assertTrue(url.endswith("/commits/v2.0.10"), url)
            return {"sha": "a" * 40}

        def download(url, target):
            self.assertEqual(url, "archive")
            with zipfile.ZipFile(target, "w") as archive:
                for path in self.source.rglob("*"):
                    if path.is_file():
                        archive.write(path, "source/" + path.relative_to(self.source).as_posix())

        bundle = self.published("2.0.10")
        (self.source / "skills-manifest.json").write_text(json.dumps(bundle.manifest), encoding="utf-8")
        with patch.object(runtime, "fetch_json", side_effect=fetch), patch.object(runtime, "download", side_effect=download):
            self.assertEqual(self.command("install", "--channel", "prerelease",
                                          "--repository", "https://github.com/example/runtime-skills",
                                          "--skill", "example-skill", "--destination", ".agents/skills"), 0)
        lock = runtime.load_lock(self.project)
        self.assertEqual(lock["policy"]["channel"], "prerelease")
        self.assertEqual(lock["source"]["release"], "v2.0.10")
        self.assertEqual(self.command("verify"), 0)

    def test_same_series_patch_then_minor_confirmation(self):
        self.assertEqual(self.install(), 0)
        self.assertEqual(self.command("channel", "--set", "prerelease"), 0)
        def resolve(repo, tag):
            return self.published(tag[1:], skill="0.1.1")
        with patch.object(runtime, "preview_tags", return_value=["v0.2.0", "v0.1.2"]), \
                patch.object(runtime, "remote_source", side_effect=resolve) as remote:
            self.assertEqual(self.command("sync"), 10)
            self.assertEqual(remote.call_args.args[1], "v0.1.2")
            self.assertEqual(runtime.load_lock(self.project)["source"]["release"], "v0.1.2")
            self.assertEqual(self.command("verify"), 0)
            with patch.object(runtime, "preview_tags", return_value=["v0.1.2"]):
                remote.reset_mock()
                self.assertEqual(self.command("sync"), 0)
                remote.assert_not_called()
            self.assertEqual(self.command("status", "--check-remote"), 10)
            self.assertEqual(self.command("diff"), 0)
            self.assertEqual(remote.call_args.args[1], "v0.2.0")
            self.assertEqual(self.command("sync"), 10)
            self.assertEqual(self.command("update"), 1)
            self.assertEqual(self.command("update", "--allow", "minor"), 0)
        lock = runtime.load_lock(self.project)
        self.assertEqual(lock["source"]["release"], "v0.2.0")
        self.assertEqual(lock["policy"]["channel"], "prerelease")
        self.assertEqual(self.command("verify"), 0)

    def test_no_preview_and_major_release_never_silently_install(self):
        self.install()
        self.assertEqual(self.command("channel", "--set", "prerelease"), 0)
        before = runtime.load_lock(self.project)
        with patch.object(runtime, "preview_tags", return_value=[]), patch.object(runtime, "remote_source") as remote:
            self.assertEqual(self.command("sync"), 0)
            remote.assert_not_called()
        with patch.object(runtime, "preview_tags", return_value=["v1.0.0"]), \
                patch.object(runtime, "remote_source", return_value=self.published("1.0.0")):
            self.assertEqual(self.command("sync"), 10)
            self.assertEqual(self.command("update", "--allow", "minor"), 1)
        self.assertEqual(runtime.load_lock(self.project), before)

    def test_legacy_lock_stable_and_no_channel_leak(self):
        self.install()
        path = self.project / runtime.LOCK_NAME
        lock = runtime.load_lock(self.project)
        del lock["policy"]["channel"]
        del lock["source"]["release_version"]
        lock["source"]["release"] = "v0.1.0"
        runtime.write_json_atomic(path, lock)
        with patch.object(runtime, "preview_tags") as previews, \
                patch.object(runtime, "remote_source", return_value=self.published("0.1.1")) as remote:
            self.assertEqual(self.command("sync"), 1)
            self.assertEqual(remote.call_args.args[1], "latest")
            self.assertEqual(runtime.load_lock(self.project), lock)
            remote.return_value = self.published("0.1.1", "stable")
            self.assertEqual(self.command("sync"), 0)
            previews.assert_not_called()
        self.assertEqual(runtime.load_lock(self.project)["policy"]["channel"], "stable")

    def test_permanent_pin_is_independent_of_phase_and_checks_drift(self):
        self.install()
        self.assertEqual(self.command("channel", "--set", "pinned"), 0)
        self.assertEqual(self.command("pin", "--reason", "release"), 0)
        self.assertEqual(self.command("channel", "--set", "stable"), 1)
        self.assertEqual(self.command("unpin"), 0)
        with patch.object(runtime, "remote_source") as remote, patch.object(runtime, "preview_tags") as previews:
            self.assertEqual(self.command("status", "--check-remote"), 0)
            self.assertEqual(self.command("sync", "--release", "latest"), 0)
            self.assertEqual(self.command("update", "--ignore-pin"), 1)
            self.assertEqual(self.install(), 1)
            remote.assert_not_called()
            previews.assert_not_called()
        self.assertEqual(runtime.load_lock(self.project)["policy"]["channel"], "pinned")
        (self.project / ".agents/skills/example-skill/SKILL.md").write_text("changed", encoding="utf-8")
        self.assertEqual(self.command("sync"), 2)
        self.assertEqual(self.command("channel", "--set", "prerelease"), 1)

    def test_active_phase_pin_blocks_update(self) -> None:
        self.assertEqual(self.install(), 0)
        self.assertEqual(
            runtime.main(
                ["pin", "--project", str(self.project), "--reason", "phase-01"]
            ),
            0,
        )
        self.write_source("0.1.1", "second\n")
        result = runtime.main(
            ["update", "--source", str(self.source), "--project", str(self.project)]
        )
        self.assertEqual(result, 1)
        content = (
            self.project / ".agents/skills/example-skill/SKILL.md"
        ).read_text(encoding="utf-8")
        self.assertIn("first", content)


if __name__ == "__main__":
    unittest.main()
