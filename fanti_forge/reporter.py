"""報告產出器"""
from pathlib import Path
from typing import Any


def format_scan_report(stats: dict[str, Any]) -> str:
    lines = [
        "[FANTI-FORGE SCAN REPORT]",
        f"Files scanned:         {stats['files_scanned']}",
        f"Files with \\uXXXX:    {stats['files_with_escapes']}",
        f"Files with simplified: {stats['files_with_simplified']}",
        f"Total escapes:         {stats['total_escapes']}",
        "",
    ]
    if stats["by_file"]:
        lines.append("[Files needing attention]")
        by_file = sorted(
            stats["by_file"], key=lambda x: (-x["escapes"], x["path"])
        )
        for item in by_file[:50]:
            flags = []
            if item["escapes"] > 0:
                flags.append(f"{item['escapes']} esc")
            if item["has_simplified"]:
                flags.append("simp")
            lines.append(f"  [{', '.join(flags):15}] {item['path']}")
        if len(by_file) > 50:
            lines.append(f"  ... and {len(by_file) - 50} more")
    return "\n".join(lines)


def format_convert_report(
    files_changed: int, total_diffs: int, files_escaped: int, total_escapes: int
) -> str:
    return "\n".join([
        "[FANTI-FORGE CONVERT REPORT]",
        f"Files decoded (\\uXXXX):  {files_escaped}",
        f"Total escapes decoded:   {total_escapes}",
        f"Files converted (s2twp): {files_changed}",
        f"Total line diffs:        {total_diffs}",
    ])
