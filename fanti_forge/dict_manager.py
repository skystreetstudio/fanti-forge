"""字典管理 — 內建 738 條 + 使用者擴充"""
import json
from pathlib import Path

BUILTIN_DICT = Path(__file__).parent.parent / "data" / "dict.json"
USER_DICT = Path.home() / ".fanti-forge" / "user-dict.json"


def load_builtin() -> dict:
    if not BUILTIN_DICT.exists():
        return {}
    with BUILTIN_DICT.open("r", encoding="utf-8") as f:
        d = json.load(f)
    return {k: v for k, v in d.items() if not k.startswith("_")}


def load_user() -> dict:
    if not USER_DICT.exists():
        return {}
    with USER_DICT.open("r", encoding="utf-8") as f:
        d = json.load(f)
    return {k: v for k, v in d.items() if not k.startswith("_")}


def load_merged() -> dict:
    """合併 builtin + user,user 覆蓋 builtin"""
    merged = {**load_builtin(), **load_user()}
    # 長 key 在前避免短 key 先吃掉長 key
    return dict(sorted(merged.items(), key=lambda x: -len(x[0])))


def add_to_user(en: str, zh: str) -> None:
    USER_DICT.parent.mkdir(parents=True, exist_ok=True)
    existing = {}
    if USER_DICT.exists():
        with USER_DICT.open("r", encoding="utf-8") as f:
            existing = json.load(f)
    existing[en] = zh
    with USER_DICT.open("w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)


def remove_from_user(en: str) -> bool:
    if not USER_DICT.exists():
        return False
    with USER_DICT.open("r", encoding="utf-8") as f:
        existing = json.load(f)
    if en not in existing:
        return False
    del existing[en]
    with USER_DICT.open("w", encoding="utf-8") as f:
        json.dump(existing, f, ensure_ascii=False, indent=2)
    return True
