"""OpenCC s2twp 包裝 — 簡→繁含台灣慣用詞"""
from pathlib import Path

try:
    from opencc import OpenCC
except ImportError:
    raise ImportError(
        "缺少 opencc-python-reimplemented。請執行: uv pip install opencc-python-reimplemented"
    )


class Converter:
    """OpenCC 包裝器,預設 s2twp (Simplified → Taiwan Traditional with phrase)"""

    PROFILES = {
        "s2twp": "簡→繁 (台灣慣用詞,預設)",
        "s2t": "簡→繁 (基礎)",
        "s2hk": "簡→繁 (香港慣用詞)",
        "t2s": "繁→簡",
    }

    def __init__(self, profile: str = "s2twp"):
        if profile not in self.PROFILES:
            raise ValueError(f"未知 profile: {profile}。可用: {list(self.PROFILES)}")
        self.profile = profile
        self.cc = OpenCC(profile)

    def convert(self, text: str) -> str:
        return self.cc.convert(text)

    def convert_file(self, path: Path) -> tuple[int, bool]:
        """轉換單檔。回傳 (改動行數, 是否有改動)"""
        src = path.read_text(encoding="utf-8")
        converted = self.convert(src)
        if converted == src:
            return 0, False
        diff_lines = sum(
            1
            for a, b in zip(src.splitlines(), converted.splitlines())
            if a != b
        )
        path.write_text(converted, encoding="utf-8")
        return diff_lines, True
