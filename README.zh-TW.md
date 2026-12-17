<div align="center">

# Shared Work State

**在不同對話、不同 AI 之間交接工作，不再遺失脈絡。**

一個適用於 Claude Code 與 Codex 的 skill：在專案裡維護幾份純 Markdown 紀錄，<br>
讓下一個對話（或下一個 AI）知道你要什麼、做到哪裡、哪些事已經拍板。

[![test](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml/badge.svg)](https://github.com/vesperadriangray-source/shared-work-state/actions/workflows/test.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Claude Code](https://img.shields.io/badge/Claude%20Code-plugin-D97757)
![Codex](https://img.shields.io/badge/Codex-skill-111111)

[English](README.md) · **繁體中文** · [简体中文](README.zh-CN.md)

</div>

---

## 目錄

- [為什麼需要](#為什麼需要)
- [運作方式](#運作方式)
- [安裝](#安裝)
- [使用](#使用)
- [四份紀錄](#四份紀錄)
- [可選 Hooks](#可選-hooks)
- [設計原則](#設計原則)
- [開發](#開發)
- [授權](#授權)

## 為什麼需要

長期專案往往跨越多個上下文視窗。換對話、壓縮上下文，或在 Claude Code 與 Codex 之間切換時，新的 AI 常常會：

- 重問你已經回答過的問題；
- 重做已經完成的工作；
- 悄悄推翻你已經做過的決定；
- 偏離你真正的要求。

**Shared Work State** 用一套極小、不綁定特定 AI 的約定解決這件事：四份 Markdown 紀錄加一份共用的 `AGENTS.md`，由當前負責工作的 AI 維護。不需要伺服器、資料庫或同步工具，一切都在你的 repo 裡，由 Git 版本控管。

## 運作方式

```text
your-project/
├── AGENTS.md              # Codex 與 Claude Code 共用規則
├── CLAUDE.md              # @AGENTS.md（保留既有內容）
└── docs/work-state/
    ├── INTENT.md          # ★ 目的、終態、硬約束、使用者原話
    ├── DECISIONS.md       # 使用者明確確認的決策
    ├── STATE.md           # 已完成／進行中／下一步／未驗證假設
    ├── LEADS.md           # 檢查發現的線索及處理結果
    └── sources/           # 參考資料
```

每輪結束前，當前 AI 只問自己一個問題：

> *如果不記下來，下一個接手的人會不會誤解目標、重複工作、違背決定，或遺失重要成果與證據？*

**不會** → 直接回答，不為此讀檔，也不播報「無需更新」。
**會** → 只讀取並更新相關檔案，一次集中處理。

讀取優先順序讓上下文保持精簡：**INTENT** 必讀 → **DECISIONS** 相關時查 → **STATE / LEADS** 有明確理由才讀。

## 安裝

### Claude Code — 外掛市集（推薦）

不需 clone，可原地更新：

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

之後更新：

```text
/plugin marketplace update shared-work-state
```

也可以在終端機用 `claude plugin marketplace add …` / `claude plugin install …`。安裝後以 `/shared-work-state:shared-work-state` 呼叫。

### Claude Code — 手動安裝

把 skill 資料夾複製到個人 skills 目錄：

```bash
git clone https://github.com/vesperadriangray-source/shared-work-state.git
cp -r shared-work-state/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/vesperadriangray-source/shared-work-state.git
Copy-Item -Recurse shared-work-state\skills\shared-work-state "$HOME\.claude\skills\"
```

只想用在單一專案，就複製到 `<專案>/.claude/skills/`。之後以 `/shared-work-state` 呼叫。

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### 需求

- skill 本身是純 Markdown，無需安裝任何東西。
- **可選**的 Hook 腳本需要 Python 3.10+（僅標準函式庫）。

## 使用

在專案中明確啟用：

```text
/shared-work-state
```

首次使用時，AI 會依內建範本建立 `AGENTS.md`、`CLAUDE.md` 與 `docs/work-state/`；已有專案規則會合併，不會覆蓋。

尚未啟用時，若專案規模大、預計跨多次對話，AI 可能會**詢問**是否啟用，並等待你的答覆。臨時問答不會觸發；你拒絕後，同一專案不會再問。

常用說法：

| 你說 | AI 會 |
|---|---|
| 「更新現狀」 | 更新 `STATE.md` 並提交相關變更（不會自動 push）。 |
| 「複述一下進度」 | 說明當前工作、已確認事項與下一步。 |
| 「這輪不記錄」 | 僅本輪跳過紀錄。 |
| 「檢查 X」 | 只檢查指定範圍，線索記入 `LEADS.md`，等你決定前不會動手修改。 |

> [!NOTE]
> skill 的指令與範本以簡體中文撰寫；無論你用什麼語言對話，AI 都能照常遵循。

## 四份紀錄

| 檔案 | 保存內容 | 規則 |
|---|---|---|
| **INTENT.md** | 目的、終態、硬約束、使用者原話、模型回應要點 | 原話只追加並註明日期；頂部三項須使用者確認才能修改；模型建議不視為使用者意圖。 |
| **DECISIONS.md** | 使用者明確確認的決策 | 背景、決策、當時依據、否決方案、反悔成本。舊條目不改寫，以新條目取代。 |
| **STATE.md** | 已完成（附來源）、進行中、下一步、未驗證假設 | 覆寫為*當前*狀態；「已驗證」須附證據或可重現方法。 |
| **LEADS.md** | 使用者要求檢查所產生的線索 | 類型（issue / question / suggestion）、是否阻塞、位置、為何重要、如何核實；使用者裁定前維持「未查」。 |

**決策保護**：已確認的決策視為約束。只有在當時依據被證實為假、違反 INTENT，或存在先前未向使用者說明的不可逆後果時，AI 才能請求重開，而且只提一次。

## 可選 Hooks

沒有 Hooks 時，skill 依靠 AI 每輪自行判斷。若想多一層保障，`scripts/runtime.py` 為 Claude Code 與 Codex 實作了一套**需主動啟用**的 Hook 協議：

- `UserPromptSubmit` 建立本輪並注入提醒與可直接執行的 `mark` 指令。
- `Stop`：AI 已標記 `updated`、`no_change`、`skipped` 或 `failed` 即放行；否則**最多**要求補跑一次。
- `SessionStart` / `PostCompact` 提醒 AI 重讀 INTENT。

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

安裝 skill 不會啟用任何 Hook。只有專案內存在 `.shared-work-state/config.json` 且為 `{"enabled": true}`，並由你自行在客戶端註冊後才會運作。腳本不修改文件、不呼叫模型、不執行 Git、不連網，故障時放行。完整協議見 [`references/hooks.md`](skills/shared-work-state/references/hooks.md)。

## 設計原則

- **不綁定特定 AI**。Claude Code 與 Codex 地位對等，由你決定誰主導。
- **共享成果，不共享推理**。紀錄只存意圖、成果與證據，不存思考過程。
- **預設安靜**。不播報「無需更新」、不額外讀檔、不另開維護子代理。
- **決定權在使用者**。AI 不代你確認、不擴大範圍、不記錄密碼或權杖。
- **純檔案 + Git**。Git 記錄實際變更，STATE 記錄 AI 的自述，兩者可互相對照。

## 開發

```text
.
├── .claude-plugin/          # marketplace.json + plugin.json
└── skills/shared-work-state/
    ├── SKILL.md             # skill 本體
    ├── assets/templates/    # AGENTS / INTENT / STATE / DECISIONS / LEADS
    ├── references/          # 首次建立說明 + Hook 協議
    ├── scripts/runtime.py   # 可選 Hook 腳本（僅標準函式庫）
    └── tests/               # 以模擬事件執行的單元測試
```

執行測試：

```bash
python -B -m unittest discover -s skills/shared-work-state/tests -v
```

歡迎提出 Issue 與 Pull Request。

## 授權

[MIT](LICENSE)
