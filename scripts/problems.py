#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""CodeJudge 题库快捷管理（管理员用）。

零依赖，只用 Python 标准库。所有改动默认自动备份到 .workbuddy/problem-backups/，
并在结束后重建 frontend/src/data/problems.json（除非 --no-build）。

常用：
  python scripts/problems.py list
  python scripts/problems.py new P44 --title "新题"
  python scripts/problems.py insert --after P5 --title "插在 P5 后面"
  python scripts/problems.py set P9 --difficulty 困难 --time-ms 3000
  python scripts/problems.py meta P9 --json '{"topic":"贪心"}'
  python scripts/problems.py statement P9 --file D:\\tmp\\stmt.md --sync-tests
  python scripts/problems.py test P9 add 2 --in D:\\tmp\\2.in --out D:\\tmp\\2.out
  python scripts/problems.py reference P9 add D:\\tmp\\interval.C
  python scripts/problems.py overwrite P9 --from D:\\tmp\\P9
  python scripts/problems.py delete P44 --renumber --yes
  python scripts/problems.py validate
  python scripts/problems.py build

查看全部子命令：python scripts/problems.py --help
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
# 允许用环境变量指向临时题库做演练，避免误改真实题库
PROBLEMS = Path(os.environ.get("CODEJUDGE_PROBLEMS_DIR", ROOT / "problems"))
BACKUPS = Path(os.environ.get("CODEJUDGE_BACKUP_DIR", ROOT / ".workbuddy" / "problem-backups"))
BUILD_SCRIPT = ROOT / "scripts" / "build-problem-data.mjs"
ID_RE = re.compile(r"^P(\d+)$")
SAFE_RE = re.compile(r"^[A-Za-z0-9_.-]{1,64}$")


# ---------- 基础工具 ----------

def pid_key(name: str):
    m = ID_RE.match(name)
    return (0, int(m.group(1)), "") if m else (1, 0, str(name))


def dirs() -> list[str]:
    if not PROBLEMS.is_dir():
        return []
    return sorted(
        (p.name for p in PROBLEMS.iterdir() if p.is_dir() and (p / "problem.json").is_file()),
        key=pid_key,
    )


def root_of(pid: str) -> Path:
    return PROBLEMS / pid


def require(pid: str) -> Path:
    p = root_of(pid)
    if not p.is_dir() or not (p / "problem.json").is_file():
        die(f"题目不存在或没有 problem.json：{pid}")
    return p


def die(msg: str, code: int = 2):
    print(f"错误：{msg}", file=sys.stderr)
    raise SystemExit(code)


def load_meta(pid: str) -> dict[str, Any]:
    p = require(pid) / "problem.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        die(f"{pid}/problem.json 无法解析：{e}")


def save_meta(pid: str, meta: dict[str, Any]):
    (require(pid) / "problem.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def deep_merge(base: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
    out = dict(base)
    for k, v in patch.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def backup(paths: list[Path], label: str):
    """改动前备份；复制失败直接中止，绝不先删后备份。"""
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = BACKUPS / f"{stamp}-{label}"
    dest.mkdir(parents=True, exist_ok=False)
    for p in paths:
        if not p.exists():
            continue
        target = dest / p.name
        if p.is_dir():
            shutil.copytree(p, target)
        else:
            shutil.copy2(p, target)
    print(f"[备份] {dest}")


def maybe_build(do_build: bool):
    if not do_build:
        return
    if not BUILD_SCRIPT.is_file():
        die(f"找不到构建脚本：{BUILD_SCRIPT}")
    r = subprocess.run(["node", str(BUILD_SCRIPT)], cwd=ROOT)
    if r.returncode:
        die("重建 frontend/src/data/problems.json 失败", r.returncode)


def safe_name(name: str) -> bool:
    return bool(SAFE_RE.match(name)) and name not in (".", "..")


def read_text_arg(value: str | None, file: str | None, what: str) -> str | None:
    if file:
        p = Path(file)
        if not p.is_file():
            die(f"{what} 文件不存在：{file}")
        return p.read_text(encoding="utf-8")
    if value is not None:
        return value
    return None


# ---------- 题号 / 重编号 ----------

def update_id_in_dir(p: Path, new_id: str):
    """改目录里的身份痕迹：problem.json.id、题面首行标题、reference/Pn.* 文件名。"""
    meta_path = p / "problem.json"
    if meta_path.is_file():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            old_id = str(meta.get("id", ""))
            meta["id"] = new_id
            save_meta(p.name, meta)
        except (OSError, json.JSONDecodeError):
            old_id = ""
    else:
        old_id = ""
    stmt = p / "statement.md"
    if stmt.is_file() and old_id:
        text = stmt.read_text(encoding="utf-8")
        first, sep, rest = text.partition("\n")
        if re.match(rf"^#\s*{re.escape(old_id)}\b", first):
            stmt.write_text(f"# {new_id}" + re.sub(rf"^{re.escape(old_id)}\b", "", first[1:], count=1) + sep + rest, encoding="utf-8")
    ref = p / "reference"
    if ref.is_dir() and old_id:
        for f in list(ref.iterdir()):
            if f.is_file() and f.name.startswith(old_id + "."):
                f.rename(ref / (new_id + f.name[len(old_id):]))


def remap(mapping: dict[str, str]):
    """先全部挪到临时名，再落到目标名，避免 P6→P7 时撞车。"""
    tmp: dict[str, Path] = {}
    token = f".__remap_{os.getpid()}_"
    for i, old in enumerate(mapping):
        src = root_of(old)
        if not src.is_dir():
            continue
        t = PROBLEMS / f"{token}{i}"
        src.rename(t)
        tmp[old] = t
    for old, t in tmp.items():
        new = mapping[old]
        dest = root_of(new)
        if dest.exists():
            shutil.rmtree(dest)
        t.rename(dest)
        update_id_in_dir(dest, new)


def renumber_all():
    order = dirs()
    mapping = {old: f"P{i + 1}" for i, old in enumerate(order)}
    changed = {k: v for k, v in mapping.items() if k != v}
    if changed:
        backup([PROBLEMS / d for d in changed], "renumber")
        remap(changed)
    print(f"重编号完成：{len(order)} 道题 → P1..P{len(order)}（变更 {len(changed)} 项）")


# ---------- 创建 / 模板 ----------

def skeleton_meta(pid: str, title: str, ctype: str, language: str) -> dict[str, Any]:
    return {
        "id": pid,
        "title": title,
        "topic": None,
        "difficulty": None,
        "language": language,
        "source": None,
        "contest_type": ctype,
        "build": {"command": "g++ -O2 -std=c++17 -o {bin} {src}", "src": "main.cpp"},
        "limits": {"time_ms": 1000, "memory_mb": 256},
        "score": 100,
        "compare_mode": "trim",
    }


def skeleton_statement(pid: str, title: str) -> str:
    return (
        f"# {pid} {title}\n\n"
        "## 题目背景\n\n（在此填写题面）\n\n"
        "## 输入格式\n\n（在此填写输入格式）\n\n"
        "## 输出格式\n\n（在此填写输出格式）\n\n"
        "## 样例输入\n\n```\n0 0\n```\n\n"
        "## 样例输出\n\n```\n0\n```\n\n"
        "## 数据范围\n\n- （在此填写数据范围）\n"
    )


def make_skeleton(target: Path, pid: str, title: str, ctype: str, language: str):
    target.mkdir(parents=True, exist_ok=True)
    (target / "tests").mkdir(exist_ok=True)
    (target / "reference").mkdir(exist_ok=True)
    (target / "problem.json").write_text(
        json.dumps(skeleton_meta(pid, title, ctype, language), ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (target / "statement.md").write_text(skeleton_statement(pid, title), encoding="utf-8")
    (target / "tests" / "1.in").write_text("0 0\n", encoding="utf-8")
    (target / "tests" / "1.out").write_text("0\n", encoding="utf-8")
    src = f"{pid}.cpp" if language == "C++" else f"{pid}.c"
    (target / "reference" / src).write_text(
        "#include <bits/stdc++.h>\nusing namespace std;\nint main() {\n"
        "    long long a, b;\n    cin >> a >> b;\n    cout << a + b << \"\\n\";\n"
        "    return 0;\n}\n",
        encoding="utf-8",
    )


def copy_into(src_dir: Path, dst_dir: Path):
    if not src_dir.is_dir():
        die(f"来源目录不存在：{src_dir}")
    for item in src_dir.iterdir():
        target = dst_dir / item.name
        if item.is_dir():
            shutil.copytree(item, target, dirs_exist_ok=True)
        else:
            shutil.copy2(item, target)


# ---------- 样例抽取（与 build-problem-data.mjs 同源） ----------

def extract_samples(md: str) -> list[tuple[str, str]]:
    lines = md.splitlines()
    inputs: list[str] = []
    outputs: list[str] = []
    target: list[str] | None = None
    fence = ""
    buf: list[str] = []
    for line in lines:
        t = line.strip()
        m = re.match(r"^##\s*样例(输入|输出)", t)
        if m:
            target = inputs if "输入" in m.group(1) else outputs
            continue
        if target is not None and t.startswith("```"):
            if fence:
                target.append("\n".join(buf))
                buf, fence = [], ""
            else:
                fence = "```"
            continue
        if fence:
            buf.append(line)
    return [(i, o) for i, o in zip(inputs, outputs)]


# ---------- 子命令 ----------

def cmd_list(args):
    order = dirs()
    if not order:
        print("题库为空")
        return
    print(f"{'ID':<7} {'语言':<5} {'构建':<6} {'用例':>4} {'时限':>7}  标题")
    for pid in order:
        meta = load_meta(pid)
        build = meta.get("build") or {}
        mode = "make" if build.get("target") or build.get("command") == "make" else "g++"
        tests = list((root_of(pid) / "tests").glob("*.in")) if (root_of(pid) / "tests").is_dir() else []
        lang = meta.get("language") or ("C" if str(build.get("src", "")).lower().endswith(".c") else "C++")
        tl = (meta.get("limits") or {}).get("time_ms", 1000)
        print(f"{pid:<7} {lang:<5} {mode:<6} {len(tests):>4} {tl:>5}ms  {meta.get('title', '')}")


def cmd_show(args):
    p = require(args.pid)
    meta = load_meta(args.pid)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    print("\n文件：")
    for f in sorted(p.rglob("*")):
        if f.is_file():
            print("  " + str(f.relative_to(p)).replace("\\", "/"))


def cmd_new(args):
    pid = args.pid
    if not ID_RE.match(pid):
        die("题目 id 必须形如 P1 / P44")
    if root_of(pid).exists() and not args.force:
        die(f"目录已存在：{pid}（加 --force 覆盖）")
    if root_of(pid).exists():
        backup([root_of(pid)], f"overwrite-{pid}")
        shutil.rmtree(root_of(pid))
    make_skeleton(root_of(pid), pid, args.title or f"题目 {pid}", args.type, args.language)
    if args.source:
        copy_into(Path(args.source), root_of(pid))
        update_id_in_dir(root_of(pid), pid)
    print(f"已创建题目 {pid}")
    maybe_build(not args.no_build)


def cmd_insert(args):
    order = dirs()
    if not order:
        die("题库为空，请先用 new 创建第一道题")
    anchors = [a for a in (args.after, args.before) if a]
    for a in anchors:
        if a not in order:
            die(f"锚点题目不存在：{a}")
    if args.after and args.before:
        die("--after 与 --before 只能用一个")
    if args.at is not None:
        idx = max(0, min(args.at - 1, len(order)))
    elif args.after:
        idx = order.index(args.after) + 1
    elif args.before:
        idx = order.index(args.before)
    else:
        idx = len(order)
    new_id = f"P{idx + 1}"
    tmp = PROBLEMS / f".__new_{os.getpid()}"
    if tmp.exists():
        shutil.rmtree(tmp)
    make_skeleton(tmp, new_id, args.title or f"题目 {new_id}", args.type, args.language)
    if args.source:
        copy_into(Path(args.source), tmp)
        update_id_in_dir(tmp, new_id)

    backup([PROBLEMS / d for d in order[idx:]], f"insert-{new_id}")
    # 后面的题整体后移一位：按当前位置重编号，天然容忍原有断号
    shift = {old: f"P{pos + 2}" for pos, old in enumerate(order) if pos >= idx}
    remap(shift)
    tmp.rename(root_of(new_id))
    update_id_in_dir(root_of(new_id), new_id)
    print(f"已在第 {idx + 1} 位插入 {new_id}（后续 {len(shift)} 道题已后移）")
    maybe_build(not args.no_build)


def cmd_set(args):
    meta = load_meta(args.pid)
    patch: dict[str, Any] = {}
    for key in ("title", "topic", "difficulty", "source", "contest_type", "language", "score", "compare_mode"):
        v = getattr(args, key)
        if v is not None:
            patch[key] = v
    limits = {}
    if args.time_ms is not None:
        limits["time_ms"] = args.time_ms
    if args.memory_mb is not None:
        limits["memory_mb"] = args.memory_mb
    if limits:
        patch["limits"] = limits
    build = {}
    if args.build_command is not None:
        build["command"] = args.build_command
    if args.src is not None:
        build["src"] = args.src
    if args.target is not None:
        build["target"] = args.target
    if build:
        patch["build"] = build
    if not patch:
        die("没有给出任何要修改的字段")
    backup([root_of(args.pid)], f"set-{args.pid}")
    save_meta(args.pid, deep_merge(meta, patch))
    print(f"已更新 {args.pid}/problem.json：{', '.join(patch)}")
    maybe_build(not args.no_build)


def cmd_meta(args):
    p = root_of(args.pid)
    raw = read_text_arg(args.json, args.file, "meta")
    if raw is None:
        die("请用 --json 或 --file 提供内容")
    try:
        patch = json.loads(raw)
    except json.JSONDecodeError as e:
        die(f"JSON 非法：{e}")
    if not isinstance(patch, dict):
        die("meta 必须是 JSON 对象")
    meta = load_meta(args.pid) if not args.replace else {}
    backup([p], f"meta-{args.pid}")
    save_meta(args.pid, patch if args.replace else deep_merge(meta, patch))
    print(f"已{'覆盖' if args.replace else '合并'}写入 {args.pid}/problem.json")
    maybe_build(not args.no_build)


def cmd_statement(args):
    p = require(args.pid)
    text = read_text_arg(args.text, args.file, "题面")
    if text is None:
        die("请用 --text 或 --file 提供题面")
    backup([p], f"statement-{args.pid}")
    (p / "statement.md").write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    print(f"已写入 {args.pid}/statement.md")
    if args.sync_tests:
        samples = extract_samples(text)
        if not samples:
            print("警告：题面里没有可抽取的样例块，未同步测试", file=sys.stderr)
        else:
            tests = p / "tests"
            tests.mkdir(exist_ok=True)
            for i, (inp, out) in enumerate(samples, 1):
                (tests / f"{i}.in").write_text(inp.rstrip("\n") + "\n", encoding="utf-8")
                (tests / f"{i}.out").write_text(out.rstrip("\n") + "\n", encoding="utf-8")
            print(f"已从题面同步 {len(samples)} 组样例到 tests/1.in ..")
    maybe_build(not args.no_build)


def cmd_test(args):
    p = require(args.pid)
    tests = p / "tests"
    tests.mkdir(exist_ok=True)
    action = args.action
    if action == "ls":
        for f in sorted(tests.iterdir()):
            if f.is_file():
                print("  " + f.name)
        return
    if not safe_name(args.name):
        die("用例名只能含字母数字 _ . -，且不能是 . 或 ..")
    if action == "add":
        inp = read_text_arg(args.input_text, args.in_file, "输入")
        out = read_text_arg(args.output_text, args.out_file, "输出")
        if inp is None or out is None:
            die("add 需要 --in/--out 文件或 --input-text/--output-text")
        backup([p], f"test-add-{args.pid}")
        (tests / f"{args.name}.in").write_text(inp if inp.endswith("\n") else inp + "\n", encoding="utf-8")
        (tests / f"{args.name}.out").write_text(out if out.endswith("\n") else out + "\n", encoding="utf-8")
        print(f"已写入用例 {args.name}.in / {args.name}.out")
    elif action == "rm":
        targets = [tests / f"{args.name}.in", tests / f"{args.name}.out", tests / f"{args.name}.json"]
        if not any(t.exists() for t in targets):
            die(f"用例不存在：{args.name}")
        backup([p], f"test-rm-{args.pid}")
        for t in targets:
            if t.exists():
                t.unlink()
        print(f"已删除用例 {args.name}")
    maybe_build(not args.no_build)


def cmd_reference(args):
    p = require(args.pid)
    ref = p / "reference"
    ref.mkdir(exist_ok=True)
    if args.action == "ls":
        for f in sorted(ref.iterdir()):
            if f.is_file():
                print("  " + f.name)
        return
    name = args.name or (Path(args.file).name if args.file else None)
    if not name or not safe_name(name):
        die("文件名只能含字母数字 _ . -，且不能是 . 或 ..")
    target = ref / name
    if args.action == "add":
        src = Path(args.file)
        if not src.is_file():
            die(f"文件不存在：{args.file}")
        backup([p], f"ref-add-{args.pid}")
        shutil.copy2(src, target)
        print(f"已加入参考实现：{target.name}")
    elif args.action == "rm":
        if not target.is_file():
            die(f"参考文件不存在：{name}")
        backup([p], f"ref-rm-{args.pid}")
        target.unlink()
        print(f"已删除参考文件：{name}")
    maybe_build(not args.no_build)


def cmd_overwrite(args):
    p = require(args.pid)
    src = Path(args.source)
    if not src.is_dir():
        die(f"来源目录不存在：{args.source}")
    backup([p], f"overwrite-{args.pid}")
    copy_into(src, p)
    update_id_in_dir(p, args.pid)
    print(f"已用 {src} 覆盖 {args.pid}")
    maybe_build(not args.no_build)


def cmd_delete(args):
    p = require(args.pid)
    if not args.yes:
        die("删除是不可逆操作，请加 --yes 确认（已有自动备份）")
    backup([p], f"delete-{args.pid}")
    shutil.rmtree(p)
    print(f"已删除题目 {args.pid}")
    if args.renumber:
        renumber_all()
    maybe_build(not args.no_build)


def cmd_rename(args):
    old, new = args.pid, args.new_id
    if not ID_RE.match(new):
        die("新 id 必须形如 P1 / P44")
    require(old)
    if root_of(new).exists():
        die(f"目标已存在：{new}")
    backup([root_of(old)], f"rename-{old}")
    root_of(old).rename(root_of(new))
    update_id_in_dir(root_of(new), new)
    print(f"已重命名 {old} → {new}")
    if args.renumber:
        renumber_all()
    maybe_build(not args.no_build)


def cmd_renumber(args):
    renumber_all()
    maybe_build(not args.no_build)


def cmd_validate(args):
    order = [args.pid] if args.pid else dirs()
    errors = 0
    warnings = 0
    seen: dict[str, str] = {}
    for pid in order:
        p = root_of(pid)
        problems: list[str] = []
        hints: list[str] = []
        if not p.is_dir():
            print(f"[错误] {pid}: 目录不存在")
            errors += 1
            continue
        for needed in ("problem.json", "statement.md", "tests"):
            if not (p / needed).exists():
                problems.append(f"缺 {needed}")
        meta = {}
        if (p / "problem.json").is_file():
            try:
                meta = json.loads((p / "problem.json").read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError) as e:
                problems.append(f"problem.json 非法：{e}")
        for key in ("id", "title", "contest_type", "build"):
            if key not in meta:
                problems.append(f"problem.json 缺字段 {key}")
        if meta.get("id") != pid:
            problems.append(f"problem.json.id={meta.get('id')} 与目录名不一致")
        if str(meta.get("id", "")) in seen:
            problems.append(f"id 与 {seen[meta['id']]} 重复")
        if meta.get("id"):
            seen[meta["id"]] = pid
        if meta.get("contest_type") not in (None, "acm", "oi"):
            problems.append("contest_type 必须是 acm|oi")
        if not (meta.get("build") or {}).get("command"):
            problems.append("build.command 为空")
        tests = p / "tests"
        if tests.is_dir():
            ins = sorted(tests.glob("*.in"))
            for f in ins:
                if not (tests / f"{f.stem}.out").is_file():
                    problems.append(f"{f.name} 缺同名 .out")
            md = (p / "statement.md").read_text(encoding="utf-8") if (p / "statement.md").is_file() else ""
            samples = extract_samples(md)
            if not samples:
                problems.append("题面没有可抽取的样例块（前端列表不会显示样例）")
            elif len(samples) != len(ins):
                hints.append(f"题面样例 {len(samples)} 组，tests/*.in {len(ins)} 组（隐藏用例属正常）")
        print(f"{'[错误]' if problems else '[ OK ]'} {pid} {meta.get('title', '')}")
        for msg in problems:
            print(f"    - {msg}")
            errors += 1
        for msg in hints:
            print(f"    ~ {msg}")
            warnings += 1
    print(f"\n校验完成：{len(order)} 道题，{errors} 个错误，{warnings} 条提示")
    raise SystemExit(1 if errors else 0)


def cmd_build(args):
    maybe_build(True)


# ---------- CLI ----------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="problems.py",
        description="CodeJudge 题库快捷管理（默认自动备份 + 重建前端题库数据）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("list", help="列出全部题目").set_defaults(func=cmd_list)
    sp = sub.add_parser("show", help="查看某题元数据与文件清单")
    sp.add_argument("pid")
    sp.set_defaults(func=cmd_show)

    def common_create(sp):
        sp.add_argument("--title", help="题目标题")
        sp.add_argument("--type", choices=["oi", "acm"], default="oi")
        sp.add_argument("--language", choices=["C++", "C"], default="C++")
        sp.add_argument("--source", help="用该目录内容覆盖新题骨架")
        sp.add_argument("--no-build", action="store_true", help="不重建前端题库数据")

    sp = sub.add_parser("new", help="追加一道新题")
    sp.add_argument("pid")
    sp.add_argument("--force", action="store_true", help="目录已存在时覆盖")
    common_create(sp)
    sp.set_defaults(func=cmd_new)

    sp = sub.add_parser("insert", help="按位置插入新题，后续题号自动后移")
    g = sp.add_mutually_exclusive_group()
    g.add_argument("--after", metavar="PID", help="插到该题之后")
    g.add_argument("--before", metavar="PID", help="插到该题之前")
    g.add_argument("--at", type=int, metavar="N", help="插到第 N 位（1 起）")
    common_create(sp)
    sp.set_defaults(func=cmd_insert)

    sp = sub.add_parser("set", help="按字段修改 problem.json")
    sp.add_argument("pid")
    for k in ("title", "topic", "difficulty", "source", "contest_type", "language", "compare_mode"):
        sp.add_argument("--" + k.replace("_", "-"), dest=k)
    sp.add_argument("--score", type=float)
    sp.add_argument("--time-ms", type=int, dest="time_ms")
    sp.add_argument("--memory-mb", type=int, dest="memory_mb")
    sp.add_argument("--build-command", dest="build_command")
    sp.add_argument("--src")
    sp.add_argument("--target")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_set)

    sp = sub.add_parser("meta", help="合并或覆盖 problem.json 的任意 JSON")
    sp.add_argument("pid")
    g = sp.add_mutually_exclusive_group(required=True)
    g.add_argument("--json", help="JSON 字符串")
    g.add_argument("--file", help="JSON 文件路径")
    sp.add_argument("--replace", action="store_true", help="整份覆盖（默认深合并）")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_meta)

    sp = sub.add_parser("statement", help="覆盖题面 markdown")
    sp.add_argument("pid")
    g = sp.add_mutually_exclusive_group(required=True)
    g.add_argument("--text", help="题面文本")
    g.add_argument("--file", help="题面文件路径")
    sp.add_argument("--sync-tests", action="store_true", help="按题面样例块重写 tests/1.in..")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_statement)

    sp = sub.add_parser("test", help="管理测试用例")
    sp.add_argument("pid")
    sp.add_argument("action", choices=["add", "rm", "ls"])
    sp.add_argument("name", nargs="?", help="用例名（不带扩展名）")
    sp.add_argument("--in", dest="in_file", help="输入文件路径")
    sp.add_argument("--out", dest="out_file", help="输出文件路径")
    sp.add_argument("--input-text")
    sp.add_argument("--output-text")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_test)

    sp = sub.add_parser("reference", help="管理参考实现文件")
    sp.add_argument("pid")
    sp.add_argument("action", choices=["add", "rm", "ls"])
    sp.add_argument("name", nargs="?", help="reference/ 下的文件名")
    sp.add_argument("--file", help="add 时的源文件路径")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_reference)

    sp = sub.add_parser("overwrite", help="用外部目录整题覆盖")
    sp.add_argument("pid")
    sp.add_argument("--from", dest="source", required=True, help="来源目录")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_overwrite)

    sp = sub.add_parser("delete", help="删除题目")
    sp.add_argument("pid")
    sp.add_argument("--renumber", action="store_true", help="删除后把后续题号前移")
    sp.add_argument("--yes", action="store_true", help="确认删除")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_delete)

    sp = sub.add_parser("rename", help="改题号")
    sp.add_argument("pid")
    sp.add_argument("new_id")
    sp.add_argument("--renumber", action="store_true")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_rename)

    sp = sub.add_parser("renumber", help="把全部题号压成 P1..N")
    sp.add_argument("--no-build", action="store_true")
    sp.set_defaults(func=cmd_renumber)

    sp = sub.add_parser("validate", help="校验题库完整性")
    sp.add_argument("pid", nargs="?", help="只校验某题")
    sp.set_defaults(func=cmd_validate)

    sub.add_parser("build", help="仅重建 frontend/src/data/problems.json").set_defaults(func=cmd_build)
    return p


def main():
    args = build_parser().parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
