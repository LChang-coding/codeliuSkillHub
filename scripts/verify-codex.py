#!/usr/bin/env python3
"""用本地 Codex 的技能清单和 Hub 实际文件核对安装，无需发起模型请求。"""
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
MASTER = SKILLS / "poteto-mode"
ENTRY = MASTER / "SKILL.md"
SPECIALTIES = {"codeliu-" + s for s in ("architecture", "naming", "clean-code", "frontend")}


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def verify_links():
    # 只校验仓库内的 Markdown 文件和显式场景锚点，外站可用性另测。
    links = 0
    for path in [ROOT / "README.md", *ROOT.glob("agents/*.md"), *SKILLS.rglob("*.md")]:
        text = path.read_text(encoding="utf-8")
        for url in re.findall(r"\]\(([^)]+)\)", text):
            if url.startswith(("http:", "https:", "mailto:")):
                continue
            location, _, fragment = url.partition("#")
            target = (path.parent / location).resolve() if location else path
            check(ROOT in target.parents and target.exists(), f"{path} 引用了无效路径 {url}")
            if fragment:
                check(f'id="{fragment}"' in target.read_text(), f"{path} 缺少锚点 {url}")
            links += 1
    print(f"本地 Markdown 链接与锚点通过，共 {links} 处")


def verify_examples(skill, header, expected):
    groups = rows = 0
    for path in (SKILLS / skill / "references").glob("*.md"):
        active = False
        for line in path.read_text().splitlines():
            if line.startswith("| " + header):
                active = True
                groups += 1
            elif not line.startswith("|"):
                active = False
            elif active and not line.startswith("|-"):
                rows += 1
    check((groups, rows) == expected, f"{skill} 案例数量异常，实际为 {groups} 表、{rows} 行")
    print(f"{skill} 保留 {rows} 组案例")


def verify_hub():
    names = {p.parent.name for p in SKILLS.glob("*/SKILL.md")}
    leaves = {n for n in names if n.startswith("principle-")}
    router = ENTRY.read_text()
    principles = (MASTER / "references/principles.md").read_text()
    adapter = (MASTER / "references/codex.md").read_text()
    check(len(names) == 41 and len(leaves) == 24 and SPECIALTIES <= names, "技能清单有变化")
    for name in names:
        text = (SKILLS / name / "SKILL.md").read_text()
        front = text.split("---", 2)
        check(len(front) == 3 and not front[0] and f"\nname: {name}\n" in front[1]
              and "\ndescription: " in front[1], f"技能元数据有误 {name}")
        if name in leaves:
            check(f"../../{name}/SKILL.md" in principles, f"原则缺入口 {name}")
        elif name != MASTER.name:
            check(f"`{name}`" in router, f"总控缺少分发规则 {name}")
    plays = list((MASTER / "playbooks").glob("*.md"))
    check(len(plays) == 22 and all(f"../playbooks/{p.name}" in adapter for p in plays),
          "剧本数量或索引有误")
    print("总控、4 个专项、12 个原有子技能、24 条原则及 22 个剧本均可定位")
    verify_links()
    verify_examples("codeliu-naming", "你遇到的场景", (43, 300))
    verify_examples("codeliu-frontend", "真实任务或条件", (32, 256))
    return names


def request(process, method, params, request_id=None):
    message = {"jsonrpc": "2.0", "method": method, "params": params}
    if request_id is not None:
        message["id"] = request_id
    process.stdin.write(json.dumps(message) + "\n")
    process.stdin.flush()
    if request_id is None:
        return
    for line in process.stdout:
        result = json.loads(line)
        if result.get("id") == request_id:
            check("result" in result, str(result.get("error")))
            return result["result"]
    raise RuntimeError(f"Codex 未返回 {method} 结果")


def timeout(*_):
    raise TimeoutError("等待 Codex 清单超过 30 秒")


def inventory(directories):
    # 按协议先初始化，再强制刷新，避免用旧缓存猜测宿主能看到哪些技能。
    process = subprocess.Popen(["codex", "app-server", "--stdio"], text=True,
                               stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL)
    signal.signal(signal.SIGALRM, timeout)
    signal.alarm(30)
    try:
        request(process, "initialize", {"clientInfo": {"name": "hub-check", "version": "1.0"},
                "capabilities": {"experimentalApi": True}}, 1)
        request(process, "initialized", {})
        return request(process, "skills/list", {"cwds": directories, "forceReload": True}, 2)["data"]
    finally:
        signal.alarm(0)
        process.terminate()
        try:
            process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()


def verify_install(directories, names):
    home = Path(os.getenv("CODEX_HOME") or Path.home() / ".codex")
    link = home / "skills" / MASTER.name
    check(link.is_symlink() and link.resolve() == MASTER, f"请检查总控链接 {link}")
    results = inventory(directories)
    check({str(Path(r["cwd"]).resolve()) for r in results} == set(directories), "返回的工作目录不完整")
    for result in results:
        check(not result.get("errors"), str(result.get("errors")))
        skills = result["skills"]
        # 插件也可能使用 user 作用域，必须单独识别。
        local = [s for s in skills if s["scope"] == "user" and not s.get("pluginId")]
        exposed = [s for s in skills if s["name"] in names or SKILLS in Path(s["path"]).resolve().parents]
        check(len(local) == 1 and exposed == local and local[0]["enabled"]
              and Path(local[0]["path"]).resolve() == ENTRY,
              f'{result["cwd"]} 用户技能或 Hub 入口异常 {[(s["name"], s["path"]) for s in local + exposed]}')
        print(f'{result["cwd"]} 仅发现一个本地用户入口 poteto-mode，未计入系统和插件技能')


if __name__ == "__main__":
    try:
        targets = {str(ROOT), *(str(Path(p).resolve(strict=True)) for p in sys.argv[1:])}
        verify_install(sorted(targets), verify_hub())
    except (OSError, RuntimeError, ValueError, KeyError) as error:
        sys.exit(f"验证失败，{error}")
