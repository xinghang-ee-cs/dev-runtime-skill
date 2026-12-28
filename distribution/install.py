"""Install Runtime Skills from an extracted channel kit (Python 3.10+)."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent
PLUGIN = "runtime-skills"
MARKET = "runtime-skills-marketplace"


def install_codex():
    cli = shutil.which("codex")
    if not cli:
        raise ValueError("Install the Codex CLI to use its plugin commands.")
    subprocess.run([cli, "plugin", "marketplace", "add", str(KIT)], check=True)
    subprocess.run([cli, "plugin", "add", f"{PLUGIN}@{MARKET}"], check=True)


def install_skills(args):
    manifest = json.loads((KIT / "skills-manifest.json").read_text(encoding="utf-8"))
    if args.agent == "doubao":
        root = args.skills_root
        if root is None:
            root = next((p / ".user_skills" for p in (Path.cwd(), *Path.cwd().parents)
                         if p.name == "workspace" and (p / ".user_skills").is_dir()), None)
        if root is None or not root.is_dir() or root.resolve().parts[-2:] != ("workspace", ".user_skills"):
            raise ValueError("Pass --skills-root pointing to the existing workspace/.user_skills of the active Doubao Work environment.")
        project, destination = root.resolve().parent, ".user_skills"
    elif args.project is None:
        project, destination = (Path.home() / ".agents").resolve(), "skills"
    else:
        project = args.project.resolve(strict=True)
        destination = {"dsh": ".agents/skills", "workbuddy": ".codebuddy/skills"}[args.agent]
    if destination != "skills" and not project.is_dir():
        raise ValueError(f"Project directory does not exist: {project}")
    lock_path = project / "runtime-skills.lock.json"
    managed = set()
    if lock_path.exists():
        lock = json.loads(lock_path.read_text(encoding="utf-8"))
        if lock.get("source", {}).get("repository") != manifest["repository"]["url"]:
            raise ValueError(f"Another installation owns {lock_path}")
        managed = {d for record in lock["skills"].values() for d in record["destinations"]}
    for name in manifest["skills"]:
        relative = f"{destination}/{name}"
        path = project / relative
        if (path.exists() or path.is_symlink()) and relative not in managed:
            raise ValueError(f"An unmanaged Skill already exists at {path}. Review it before installation.")
        if args.agent == "dsh" and (project / ".dsh" / "skills" / name).exists():
            raise ValueError(f"A higher-priority .dsh/skills/{name} already exists in this project.")
    tool = KIT / "scripts" / "runtime-skills.py"
    command = [sys.executable, str(tool), "install"]
    if destination != "skills":
        command.extend(["--project", str(project), "--destination", destination])
    if args.channel or not lock_path.exists():
        command.extend(["--channel", args.channel or manifest["repository"]["channel"]])
    if args.source:
        command.extend(["--source", str(args.source.resolve(strict=True))])
    else:
        command.extend(["--release", "v" + manifest["release_version"], "--repository", manifest["repository"]["url"]])
    for name in manifest["skills"]:
        command.extend(["--skill", name])
    subprocess.run(command, check=True)
    subprocess.run([sys.executable, str(project / ".runtime-skills/runtime-skills.py"),
                    "verify", "--project", str(project)], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("agent", nargs="?", default="user", choices=("user", "codex", "dsh", "workbuddy", "doubao"),
                        help="Default: shared user Skills. Use codex for the optional marketplace plugin")
    parser.add_argument("--project", type=Path, help="Opt into legacy project copies for dsh or WorkBuddy")
    parser.add_argument("--skills-root", type=Path, help="Active Doubao Work workspace/.user_skills")
    parser.add_argument("--channel", choices=("stable", "prerelease", "pinned"),
                        help="Future update policy for a new directory install (default: kit channel)")
    parser.add_argument("--source", type=Path, help="Use a local source checkout for maintainer verification")
    args = parser.parse_args()
    if args.project and args.agent not in ("dsh", "workbuddy"):
        parser.error("--project applies only to dsh and workbuddy")
    if args.skills_root and args.agent != "doubao":
        parser.error("--skills-root applies only to doubao")
    if args.channel and args.agent == "codex":
        parser.error("Codex plugin updates are managed by the plugin manager")
    if args.source and args.agent == "codex":
        parser.error("Codex installs the plugin packaged in this kit")
    try:
        if args.agent == "codex":
            install_codex()
        else:
            install_skills(args)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Installation failed: {error}\n")
    print("Open a new session and ask: 使用 ai-code-inspection，只读检查当前项目的 Git 变更。")


if __name__ == "__main__":
    main()
