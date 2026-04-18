"""掃描器 — 找出檔案/目錄中的簡中殘留 + \\uXXXX escape"""
import re
from pathlib import Path
from collections import Counter

from .decoder import count_escapes
from .converter import Converter

SKIP_NAMES = {".test.tsx", ".test.ts", ".d.ts", ".spec.ts", ".spec.tsx"}
SKIP_DIRS = {"node_modules", ".next", ".git", "dist", "build", ".turbo", ".venv", "__pycache__"}


def should_skip(path: Path) -> bool:
    parts = path.parts
    if any(d in parts for d in SKIP_DIRS):
        return True
    if any(s in path.name for s in SKIP_NAMES):
        return True
    return False


def has_simplified(text: str, cc: Converter) -> bool:
    """經 s2twp 轉換後若與原文不同,表示含簡體"""
    return cc.convert(text) != text


def scan_dir(root: Path, exts: set[str] | None = None) -> dict:
    """掃描目錄,回傳統計字典"""
    exts = exts or {".tsx", ".ts", ".jsx", ".js", ".vue", ".md"}
    cc = Converter()

    stats = {
        "files_scanned": 0,
        "files_with_escapes": 0,
        "files_with_simplified": 0,
        "total_escapes": 0,
        "by_file": [],
    }

    for p in root.rglob("*"):
        if not p.is_file():
            continue
        if p.suffix not in exts:
            continue
        if should_skip(p):
            continue
        try:
            src = p.read_text(encoding="utf-8")
        except Exception:
            continue
        stats["files_scanned"] += 1

        n_esc = count_escapes(src)
        has_simp = has_simplified(src, cc)

        if n_esc > 0:
            stats["files_with_escapes"] += 1
            stats["total_escapes"] += n_esc
        if has_simp:
            stats["files_with_simplified"] += 1
        if n_esc > 0 or has_simp:
            stats["by_file"].append(
                {
                    "path": str(p.relative_to(root)),
                    "escapes": n_esc,
                    "has_simplified": has_simp,
                }
            )

    return stats
