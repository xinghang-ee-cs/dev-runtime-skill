"""Build the OpenAI plugin, local marketplace, and single-import WorkBuddy skill."""
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import tempfile
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
NAME = "runtime-skills"


def json_bytes(data):
    return (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode()


def archive(path, members):
    with ZipFile(path, "w") as bundle:
        for name, data in sorted(members.items()):
            info = ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            bundle.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)


def build(output):
    spec = importlib.util.spec_from_file_location("runtime_skills", ROOT / "scripts/runtime-skills.py")
    runtime = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = runtime
    spec.loader.exec_module(runtime)
    manifest = runtime.load_manifest(ROOT)
    version = manifest["release_version"]
    plugin = {"plugin.json": json_bytes({
        "$schema": "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json",
        "name": NAME, "version": version, "author": {"name": "xinghang-ee-cs"},
        "description": "Plan, implement, test and inspect project changes, inspect environments, build UI or personalize communication.",
        "extensions": {"com.openai": {"interface": {"displayName": "Runtime Skills",
            "shortDescription": "Plan, build, test and inspect", "category": "Productivity",
            "longDescription": "Plan project changes, implement approved work, verify delivery diagnose defects, inspect environments, build UI and adapt communication to user preferences.",
            "developerName": "xinghang-ee-cs", "capabilities": ["Planning", "Implementation", "Testing", "Code inspection", "Communication preferences", "Project environment", "UI/UX"],
            "logo": "./assets/icon.svg", "composerIcon": "./assets/icon.svg",
            "websiteURL": manifest["repository"]["url"], "supportURL": manifest["repository"]["url"] + "/issues",
            "defaultPrompt": ["只读检查当前项目的 Git 变更。"]}}}
    })}
    plugin["assets/icon.svg"] = (ROOT / "public/favicon.svg").read_bytes()
    routes = []
    buddy = {}
    for name, record in manifest["skills"].items():
        folder = ROOT / record["path"]
        routes.append(f"- {name} → references/{name}/governance.md")
        for file in runtime.iter_content_files(folder):
            relative = file.relative_to(folder).as_posix()
            data = file.read_bytes()
            plugin[f"skills/{name}/{relative}"] = data
            entry = "governance.md" if relative == "SKILL.md" else relative
            buddy[f"{NAME}/references/{name}/{entry}"] = data
    buddy[f"{NAME}/SKILL.md"] = (f"""---
name: runtime-skills
display_name: 开发规划与交付
display_name_en: Runtime Skills
description: 开发规划、按合同实现、测试验收、代码诊断、环境识别、页面交互和沟通偏好管理。按当前任务选择对应 Skill。
description_zh: 为项目做规划、实现、验收、代码检查、环境识别、页面交互或调整沟通偏好。
description_en: Plan, implement, test, inspect code and environments, build UI or adapt communication.
version: "{version}"
author: "xinghang-ee-cs"
---
按任务选一项并完整读取对应治理文件。规划用 planning，实现用 long，验收用 testing，诊断用 inspection，沟通偏好用 user-interaction-profile，环境识别用 project-environment，页面交互用 ui-ux-implementation。跨 Skill 引用按下表定位目录，SKILL.md 对应 governance.md。
文件内 references/、scripts/、assets/ 相对该治理文件所在目录解析。项目状态记录在用户的实际项目。
跨阶段按所选 Skill 的 handoff 切换。首次使用可要求“只读检查当前项目的 Git 变更”。

""" + "\n".join(routes) + "\n").encode()
    market = {"name": "runtime-skills-marketplace", "plugins": [{"name": NAME,
              "source": {"source": "local", "path": "./plugins/runtime-skills"},
              "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
              "category": "Productivity"}]}
    kit = {f"plugins/{NAME}/{path}": data for path, data in plugin.items()}
    kit[".agents/plugins/marketplace.json"] = json_bytes(market)
    for member, source in {"install.py": "distribution/install.py",
                           "INSTALL.md": "distribution/INSTALL.md",
                           "install-gui.py": "distribution/install-gui.py",
                           "skills-manifest.json": "skills-manifest.json",
                           "scripts/runtime-skills.py": "scripts/runtime-skills.py"}.items():
        kit[member] = (ROOT / source).read_bytes()
    kit["Install.cmd"] = b'@echo off\r\npython "%~dp0install-gui.py"\r\nif errorlevel 1 pause\r\n'
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as tmp:
        stage = Path(tmp)
        packages = {"runtime-skills-openai.zip": plugin, "runtime-skills-install.zip": kit,
                    "runtime-skills-workbuddy.zip": buddy}
        sums = []
        for filename, members in packages.items():
            archive(stage / filename, members)
            digest = hashlib.sha256((stage / filename).read_bytes()).hexdigest()
            sums.append(f"{digest}  {filename}")
        (stage / "SHA256SUMS").write_bytes(("\n".join(sums) + "\n").encode())
        for path in stage.iterdir():
            os.replace(path, output / path.name)
    print(f"Built Runtime Skills {version} in {output.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "build/channel-packages")
    build(parser.parse_args().output)
