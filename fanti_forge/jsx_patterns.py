"""JSX/TSX 4 種 pattern 翻譯器 (來自 multica 實戰)"""
import re
from typing import Callable

# 1. JSX 單行文字: >English<
RE_JSX_TEXT = re.compile(
    r"(>)([ \t]*)([A-Z][A-Za-z0-9][A-Za-z0-9 \-',.!?]*[A-Za-z0-9.!?])([ \t]*)(<)"
)

# 2. JSX 跨行文字: >\n  English\n  <
RE_JSX_MULTI = re.compile(
    r"(>)(\s*\n\s*)([A-Z][A-Za-z0-9 \-',.!?]{1,100}[A-Za-z0-9.!?])(\s*\n\s*)(<)"
)

# 3. Attribute: placeholder="..." title="..." label="..." 等
RE_ATTR = re.compile(
    r'(\b(?:placeholder|title|label|tooltip|aria-label|description|text|message|'
    r"emptyMessage|loadingMessage|errorMessage|successMessage|confirmText|"
    r'cancelText|submitText|buttonText|heading|subheading|caption)=["\'])'
    r'([A-Z][^"\']*?)(["\'])'
)

# 4. Object literal: label: "English" / text: "English" / 等
RE_OBJLIT = re.compile(
    r'(\b(?:label|text|name|heading|title|message|description|placeholder|'
    r"tooltip|emptyMessage|loadingMessage|errorMessage|successMessage|confirmText|"
    r'cancelText|submitText|buttonText|caption)\s*:\s*["\'])'
    r'([A-Z][^"\']*?)(["\'])'
)

# 5. toast 呼叫: toast.success("...")
RE_TOAST = re.compile(
    r'(\btoast\.(?:success|error|warning|info|loading|message)\s*\(\s*["\'])'
    r'([A-Z][^"\']*?)(["\'])'
)


def _has_cjk(s: str) -> bool:
    return any("\u4e00" <= c <= "\u9fff" for c in s)


def _translate_jsx(m: re.Match, dict_: dict) -> str:
    prefix, lead_ws, text, trail_ws, suffix = m.groups()
    key = text.strip()
    if key.isupper() and len(key) >= 3:
        return m.group(0)
    if key in dict_:
        return f"{prefix}{lead_ws}{dict_[key]}{trail_ws}{suffix}"
    return m.group(0)


def _translate_simple(m: re.Match, dict_: dict) -> str:
    prefix, text, suffix = m.groups()
    if text in dict_:
        return f"{prefix}{dict_[text]}{suffix}"
    return m.group(0)


def apply_patterns(src: str, dict_: dict) -> str:
    """套用所有 5 種 pattern 翻譯"""
    src = RE_JSX_TEXT.sub(lambda m: _translate_jsx(m, dict_), src)
    src = RE_JSX_MULTI.sub(lambda m: _translate_jsx(m, dict_), src)
    src = RE_ATTR.sub(lambda m: _translate_simple(m, dict_), src)
    src = RE_OBJLIT.sub(lambda m: _translate_simple(m, dict_), src)
    src = RE_TOAST.sub(lambda m: _translate_simple(m, dict_), src)
    return src


def collect_missing(src: str, dict_: dict) -> list[tuple[str, str]]:
    """收集未翻譯字串。回傳 [(kind, text), ...]"""
    missing = []
    for m in RE_JSX_TEXT.finditer(src):
        key = m.group(3).strip()
        if key.isupper() and len(key) >= 3:
            continue
        if _has_cjk(key):
            continue
        if key not in dict_:
            missing.append(("jsx", key))
    for m in RE_JSX_MULTI.finditer(src):
        key = m.group(3).strip()
        if _has_cjk(key):
            continue
        if key not in dict_:
            missing.append(("jsx-multi", key))
    for pat, kind in [(RE_ATTR, "attr"), (RE_OBJLIT, "obj"), (RE_TOAST, "toast")]:
        for m in pat.finditer(src):
            key = m.group(2)
            if _has_cjk(key):
                continue
            if key not in dict_:
                missing.append((kind, key))
    return missing
