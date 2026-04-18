"""\\uXXXX escape 解碼器 — 揪出 i18n 檔藏的簡體"""
import re
from pathlib import Path

ESCAPE_PAT = re.compile(r"\\u([0-9a-fA-F]{4})")


def count_escapes(text: str) -> int:
    return len(ESCAPE_PAT.findall(text))


def decode_escapes(text: str) -> str:
    """解碼所有 \\uXXXX 為實際 unicode 字元"""
    return ESCAPE_PAT.sub(lambda m: chr(int(m.group(1), 16)), text)


def decode_file(path: Path) -> tuple[int, bool]:
    """解碼單檔。回傳 (escape 數量, 是否有改動)"""
    src = path.read_text(encoding="utf-8")
    n = count_escapes(src)
    if n == 0:
        return 0, False
    decoded = decode_escapes(src)
    path.write_text(decoded, encoding="utf-8")
    return n, True
