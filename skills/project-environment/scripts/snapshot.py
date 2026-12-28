"""Local or explicitly selected Linux server facts. No deployment operations."""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path


# No project-supplied shell text, host names, environment dumps or service lists.
LINUX_QUERY = r"""set -eu
export LC_ALL=C
printf 'system=%s\n' "$(uname -s)"
printf 'arch=%s\n' "$(uname -m)"
printf 'kernel=%s\n' "$(uname -r)"
printf 'cores=%s\n' "$(getconf _NPROCESSORS_ONLN)"
awk '/^MemTotal:/ {print "memory_kib=" $2}' /proc/meminfo
df -Pk / | awk 'NR==2 {print "root_free_kib=" $4}'
if test -r /etc/os-release; then
  awk -F= '/^(ID|VERSION_ID)=/ {gsub(/"/,"",$2); print $1 "=" $2}' /etc/os-release
fi
"""


def remote_facts(alias):
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]{0,62}", alias):
        raise ValueError("Use one configured SSH alias")
    command = ["ssh", "-T", "-a", "-x", "-oBatchMode=yes",
               "-oStrictHostKeyChecking=yes", "-oUpdateHostKeys=no",
               "-oClearAllForwardings=yes", "-oConnectTimeout=10",
               alias, "sh -s"]
    result = subprocess.run(command, input=LINUX_QUERY, text=True, encoding="utf-8",
                            capture_output=True, timeout=25, check=True)
    facts = {}
    for line in result.stdout.splitlines():
        field, _, value = line.partition("=")
        if field in {"cores", "memory_kib", "root_free_kib"} and re.fullmatch(r"[0-9]{1,18}", value):
            facts[field] = int(value)
        if field in {"system", "arch", "kernel", "ID", "VERSION_ID"} and re.fullmatch(
                r"[a-zA-Z0-9._+~-]{1,96}", value):
            facts[field] = value
    if facts.get("system") != "Linux" or not {"arch", "kernel", "cores", "memory_kib",
                                               "root_free_kib"} <= facts.keys():
        raise ValueError("Incomplete Linux response")
    return facts


def local_facts(root):
    facts = dict(system=platform.system(), arch=platform.machine(), kernel=platform.release(),
                 cores=os.cpu_count(), project_free_kib=shutil.disk_usage(root).free // 1024,
                 python=platform.python_version())
    if sys.platform.startswith("linux"):
        info = Path("/proc/meminfo")
        if info.exists():
            facts["memory_kib"] = int(info.read_text().split("MemTotal:")[1].split()[0])
    elif os.name == "nt":
        import ctypes
        status = (ctypes.c_ulonglong * 8)()
        status[0] = ctypes.sizeof(status)
        if ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
            facts["memory_kib"] = status[1] // 1024
    return facts


def write_snapshot(root, target=None, alias=None):
    if not root.is_dir():
        raise ValueError("Missing project")
    if target is not None and (not re.fullmatch(r"[a-z][a-z0-9-]{0,47}", target)
                               or re.fullmatch(r"local|con|prn|aux|nul|com[0-9]|lpt[0-9]", target)):
        raise ValueError("Invalid target")
    if (target is None) != (alias is None):
        raise ValueError("Provide both target and alias")
    folder = root / ".runtime" / "project-environment"
    path = folder / "servers" / (target + ".json") if target else folder / "local.json"
    if path.resolve() != path or path.is_symlink():
        raise ValueError("Unsafe destination")
    facts = remote_facts(alias) if target else local_facts(root)
    data = {"schema": "environment-snapshot/v1", "target": target or "local",
            "source": "ssh" if target else "local",
            "observed_at": datetime.now(timezone.utc).isoformat(), "facts": facts}
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    # Standalone installs may have no sync tool or Git repository yet.
    ignore = root / ".runtime" / ".gitignore"
    if ignore.is_symlink():
        raise ValueError("Unsafe Runtime ignore file")
    if not ignore.exists():
        with ignore.open("x", encoding="utf-8") as stream:
            stream.write("*\n")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False, mode="w",
                                     encoding="utf-8") as output:
        tmp = Path(output.name)
        json.dump(data, output, indent=2)
        output.write("\n")
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
    return path.relative_to(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["local", "server"])
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--target", help="Stable non-sensitive environment label")
    parser.add_argument("--ssh-alias", help="Existing, trusted SSH config alias")
    args = parser.parse_args()
    if (args.mode == "server") != (args.target is not None and args.ssh_alias is not None):
        parser.error("Only server mode needs --target and --ssh-alias")
    try:
        print(write_snapshot(args.project.resolve(), args.target, args.ssh_alias))
    except (OSError, ValueError, subprocess.SubprocessError):
        sys.exit("Refresh failed. Do not use an earlier snapshot as current. Check access and target.")


if __name__ == "__main__":
    main()
