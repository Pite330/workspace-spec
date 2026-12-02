#!/usr/bin/env python3
"""清理 scratch/：把超过 N 天没有任何文件变动的条目移到废纸篓。

规则：
- 以条目内最新一个文件的修改时间为准（忽略 .DS_Store）。
- 名称以 "." 开头的条目、含 `.keep` 文件的目录不会被清理。
- 默认只列出（dry-run）；加 --apply 才真正移到废纸篓。
- 每次运行都追加记录到 scratch/.cleanup.log。
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


def resolve_scratch_dir(cli_value: str | None) -> Path:
    if cli_value:
        return Path(cli_value).expanduser().resolve()
    env_root = os.environ.get("WORKSPACE_ROOT")
    if env_root:
        return Path(env_root).expanduser().resolve() / "scratch"
    return Path.home() / "workspace" / "scratch"


def check_volume_mount(scratch_dir: Path) -> bool:
    """如果路径位于 /Volumes/<name>/...，校验对应外接卷已挂载。"""
    parts = scratch_dir.parts
    if len(parts) >= 3 and parts[0] == "/" and parts[1] == "Volumes":
        mount_point = Path("/") / "Volumes" / parts[2]
        return os.path.ismount(mount_point)
    return True


def latest_mtime(path: Path) -> float:
    if not path.is_dir() or path.is_symlink():
        return path.lstat().st_mtime
    latest = path.lstat().st_mtime
    for root, _dirs, files in os.walk(path):
        for f in files:
            if f == ".DS_Store":
                continue
            try:
                latest = max(latest, os.lstat(os.path.join(root, f)).st_mtime)
            except OSError:
                pass
    return latest


def size_bytes(path: Path) -> int:
    if not path.is_dir() or path.is_symlink():
        return path.lstat().st_size
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.lstat(os.path.join(root, f)).st_size
            except OSError:
                pass
    return total


def move_to_trash(target: Path) -> tuple[bool, str]:
    """优先使用 trash CLI，回退到 macOS Finder AppleScript。"""
    if shutil.which("trash"):
        res = subprocess.run(["trash", str(target)], capture_output=True, text=True)
        return res.returncode == 0, res.stderr.strip()

    if sys.platform == "darwin":
        script = f'tell application "Finder" to delete POSIX file "{target}"'
        res = subprocess.run(["osascript", "-e", script], capture_output=True, text=True)
        return res.returncode == 0, res.stderr.strip()

    return False, "未找到 trash 命令，且当前系统不支持 Finder 废纸篓回退"


def main() -> int:
    ap = argparse.ArgumentParser(description="清理 scratch/ 中长期未变动的临时条目")
    ap.add_argument("--scratch-dir", help="scratch 目录路径（默认读取 $WORKSPACE_ROOT/scratch 或 ~/workspace/scratch）")
    ap.add_argument("--days", type=int, default=60, help="超过多少天未变动则清理（默认 60）")
    ap.add_argument("--apply", action="store_true", help="真正移至废纸篓（默认仅 dry-run 预览）")
    args = ap.parse_args()

    scratch_dir = resolve_scratch_dir(args.scratch_dir)
    if not check_volume_mount(scratch_dir):
        print(f"外接卷未挂载，跳过清理: {scratch_dir}", file=sys.stderr)
        return 1
    if not scratch_dir.is_dir():
        print(f"scratch 目录不存在，退出: {scratch_dir}", file=sys.stderr)
        return 1

    now = time.time()
    stale: list[tuple[float, int, str]] = []
    total = 0

    for entry in sorted(scratch_dir.iterdir(), key=lambda p: p.name):
        if entry.name.startswith("."):
            continue
        if entry.is_dir() and (entry / ".keep").exists():
            continue
        age = (now - latest_mtime(entry)) / 86400
        if age >= args.days:
            sz = size_bytes(entry)
            stale.append((age, sz, entry.name))
            total += sz

    mode = "APPLY" if args.apply else "DRY-RUN"
    lines = [
        f"[{datetime.now():%Y-%m-%d %H:%M:%S}] {mode} dir={scratch_dir} threshold={args.days}d items={len(stale)} size={total/2**30:.2f}GB"
    ]
    for age, sz, name in sorted(stale, key=lambda x: -x[1]):
        lines.append(f"  {age:5.0f}d {sz/2**20:9.1f}MB  {name}")
        if args.apply:
            ok, err = move_to_trash(scratch_dir / name)
            if not ok:
                lines.append(f"    !! trash 失败: {err}")

    out = "\n".join(lines)
    print(out)
    if args.apply:
        log_file = scratch_dir / ".cleanup.log"
        with open(log_file, "a", encoding="utf-8") as fh:
            fh.write(out + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
