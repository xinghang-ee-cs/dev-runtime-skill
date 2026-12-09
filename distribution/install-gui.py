"""Desktop entry point for the extracted Runtime Skills kit."""
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox
import webbrowser

root = tk.Tk()
root.title("Runtime Skills 安装")
kit = Path(__file__).resolve().parent


def install(agent):
    if agent == "chatgpt":
        webbrowser.open((kit / "INSTALL.md").as_uri())
        return
    args = [sys.executable, str(kit / "install.py"), agent]
    if agent != "codex":
        doubao = agent == "doubao"
        path = filedialog.askdirectory(title="选择已有 workspace/.user_skills" if doubao else "选择项目目录")
        if not path:
            return
        args.extend(["--skills-root" if doubao else "--project", path])
    try:
        proc = subprocess.Popen(args)
    except OSError as exc:
        messagebox.showerror("安装未完成", str(exc))
        return
    for button in buttons:
        button.configure(state="disabled")
    status.set("正在安装…")

    def check():
        if proc.poll() is None:
            root.after(300, check)
            return
        for button in buttons:
            button.configure(state="normal")
        status.set("安装完成。在新会话输入：只读检查当前项目的 Git 变更。" if proc.returncode == 0
                   else "安装未完成。请查看启动窗口的错误信息。")

    check()


buttons = []
for name, agent in [("Codex", "codex"), ("DeepSeek Harness", "dsh"), ("WorkBuddy", "workbuddy"),
                    ("豆包工作独立端", "doubao"), ("ChatGPT 工作区安装说明", "chatgpt")]:
    button = tk.Button(root, text=name, command=lambda target=agent: install(target), width=36)
    button.pack(padx=16, pady=4)
    buttons.append(button)
status = tk.StringVar(value="选择要安装 Runtime Skills 的客户端")
tk.Label(root, textvariable=status, wraplength=360).pack(padx=16, pady=10)
root.mainloop()
