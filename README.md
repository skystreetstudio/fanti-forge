# 繁體熔爐 · fanti-forge

> **一鍵繁中救援艦 — 給台港澳星馬繁中圈的自救武器**
>
> `ft` | 工業級 · 硬核 · 不等上游施捨

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)

---

## 🔥 為什麼造這把熔爐

### 現實

- **GitHub 沒有強制 i18n 政策** — 開源專案要不要做繁中，全憑意願
- **Notion 等了無數年才發布繁中版** — 是業界常態，不是意外
- **多數開源專案只做 `简体中文`** — multica / linear / figma 都一樣
- **繁中族群的處理方式** — 多數用英文介面 / 忍受簡中 / 各自 fork 重造輪子

### 台灣的諷刺

- AI 晶片佔全球 **90%+**
- 軟體文化在開源圈 **話語權低到被忽略**
- 年輕世代英文不強 + 看不慣簡中 → **程式文化零入口**
- 中國同齡人 GitHub/AI 人人會，台灣年輕人只知 Threads/IG → **世代斷層**

### 為什麼不等官方做？

**因為不會做。** 繁中用戶基數 ~3000 萬 vs 簡中 10 億+，ROI 算不過。

**所以自己做。** 這把熔爐把「簡→繁」的工程流水線化,給每個繁中開發者一把標配武器。

---

## 🎯 能幹什麼

| 場景 | 指令 | 效果 |
|------|------|------|
| 看上游 repo 全簡中 | `ft go <repo-url>` | fork + 繁化 + push 到你的 GitHub |
| 已 fork 但要繁化 | `ft convert <path>` | 就地轉換整個 repo |
| i18n 檔有 `\uXXXX` 藏簡中 | `ft decode <file>` | 解碼 escape + 轉繁 |
| 掃殘留簡中 | `ft scan <path>` | 產出覆蓋率報告 |
| 補字典 | `ft dict add "EN" "繁中"` | 擴充術語對照 |
| 預覽不寫入 | `ft diff <path>` | dry-run 看 diff |

---

## 🚀 安裝

```bash
git clone https://github.com/skystreetstudio/fanti-forge.git
cd fanti-forge
uv pip install -e .

# 驗證
ft --help
```

需求: Python 3.11+ · uv · OpenCC · gh CLI (可選,用於 fork)

---

## ⚡ 30 秒上手

```bash
# 場景 1: 一鍵 fork + 繁化 + push 整個開源專案
ft go https://github.com/some-org/some-project

# 場景 2: 已有 repo 就地繁化
cd /path/to/my-fork
ft convert .

# 場景 3: 先預覽再決定
ft diff .
ft scan .    # 看殘留簡中統計
```

---

## 🛠 核心能力（來自 multica 實戰驗證）

- **OpenCC s2twp** — 簡→繁含台灣慣用詞
- **`\uXXXX` Escape 解碼** — 揪出 i18n 檔字面量藏的簡體
- **JSX/TSX 4 種 pattern 匹配** — JSX 單/跨行文字 + attribute + object literal + toast
- **738 條內建術語字典** — workspace/issue/agent/settings 等開源 SaaS 高頻詞
- **gh fork 整合** — 自動 fork + 切 zh-tw branch + 設 PRIVATE
- **覆蓋率報告** — 改動檔案清單 + 殘留 missing.txt

---

## 📐 設計原則

1. **硬核優先** — 不給花俏 GUI,CLI first,符合工程師直覺
2. **可逆操作** — 所有改動走 git,dry-run 預設開放
3. **字典可擴充** — 使用者自訂術語表覆蓋內建
4. **不碰政治** — 純技術補丁,只轉字元,不改意識形態內容
5. **社群未來式** — v0.1 先個人版,v0.2 將開 community-dict repo

---

## 🤝 貢獻

繁中圈的戰友都是貢獻者。

- 回報字典缺漏 → 開 issue
- 新增框架支援(Vue/Android/iOS) → PR 歡迎
- 成功繁化的上游專案 → 寫進 HALL-OF-FORGE 名單

---

## 📜 License

MIT License — 用它、改它、推廣它。

---

## 🔥 作者備忘

> 「那些 10-20 歲剛接觸程式的年輕人,不太懂英文也看不慣簡中,造成程式文化斷層。」
>
> 「台灣是 AI 生產領頭羊,卻在軟體文化被邊緣化 — 不是太諷刺嗎?」
>
> 這把熔爐獻給每個**不想等**的繁中開發者。

—— **老江 · skystreetstudio · 2026-04-18**
