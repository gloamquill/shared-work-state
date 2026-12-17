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

專案一做久，一個上下文視窗就裝不下了。換個對話、壓縮一次上下文，或是在 Claude Code 和 Codex 之間來回切換，接手的 AI 很容易：

- 重問你已經回答過的問題；
- 重做已經完成的工作；
- 悄悄推翻你已經做過的決定；
- 偏離你真正的要求。

Shared Work State 的做法很簡單：讓每個 AI 讀同一組筆記，並負責把它保持在最新狀態。筆記是四份 Markdown 紀錄加一份共用的 `AGENTS.md`，誰在做事就由誰維護。不用伺服器、資料庫或同步工具，檔案就放在你的 repo 裡，每次改動 Git 都記得到。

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

每次回覆前，當前的 AI 先問自己一句：

> *如果不記下來，下一個接手的人會不會誤解目標、重複工作、違背決定，或遺失重要成果與證據？*

答案是不會，就直接回覆，不去翻檔案，也不特地說「沒有要更新」。答案是會，就只讀受影響的檔案，一次改完。

讀取有固定順序，上下文才不會膨脹。INTENT 每次必讀；任務碰到已做的決定時才查 DECISIONS；STATE 和 LEADS 要有具體理由才打開。

## 安裝

### Claude Code 外掛市集（推薦）

不用 clone，更新也是原地完成：

```text
/plugin marketplace add vesperadriangray-source/shared-work-state
/plugin install shared-work-state@shared-work-state
```

要更新時：

```text
/plugin marketplace update shared-work-state
```

在終端機裡用 `claude plugin marketplace add …` 和 `claude plugin install …` 效果一樣。裝好後用 `/shared-work-state:shared-work-state` 呼叫。

### Claude Code 手動安裝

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

只想在某個專案裡用，就改複製到 `<專案>/.claude/skills/`。兩種裝法都用 `/shared-work-state` 呼叫。

### Codex

```bash
cp -r shared-work-state/skills/shared-work-state ~/.codex/skills/
```

### 需求

- skill 本身就是 Markdown，不用再裝別的。
- Hook 腳本是可選的，需要 Python 3.10 以上，只用標準函式庫。

## 使用

在專案裡開啟：

```text
/shared-work-state
```

第一次用時，AI 會照內建範本建立 `AGENTS.md`、`CLAUDE.md` 和 `docs/work-state/`。專案原本就有規則的話，會合併進去，不會蓋掉。

還沒開啟時，如果專案很大、看起來要跨好幾次對話，AI 可能會提議開啟，然後等你回答。臨時的問答不會觸發。你拒絕過一次，同一個專案就不會再問。

工作中可以這樣說：

| 你說 | AI 會 |
|---|---|
| 「更新現狀」 | 更新 `STATE.md` 並提交相關變更（不會自動 push）。 |
| 「複述一下進度」 | 說明當前工作、已確認事項與下一步。 |
| 「這輪不記錄」 | 僅本輪跳過紀錄。 |
| 「檢查 X」 | 只檢查指定範圍，線索記入 `LEADS.md`，等你決定前不會動手修改。 |

> [!NOTE]
> skill 的指令和範本是簡體中文寫的，不管你用哪種語言對話，AI 都能照著做。

## 四份紀錄

| 檔案 | 保存內容 | 規則 |
|---|---|---|
| **INTENT.md** | 目的、終態、硬約束、使用者原話、模型回應要點 | 原話只追加並註明日期；頂部三項須使用者確認才能修改；模型建議不視為使用者意圖。 |
| **DECISIONS.md** | 使用者明確確認的決策 | 背景、決策、當時依據、否決方案、反悔成本。舊條目不改寫，以新條目取代。 |
| **STATE.md** | 已完成（附來源）、進行中、下一步、未驗證假設 | 覆寫為*當前*狀態；「已驗證」須附證據或可重現方法。 |
| **LEADS.md** | 使用者要求檢查所產生的線索 | 類型（issue / question / suggestion）、是否阻塞、位置、為何重要、如何核實；使用者裁定前維持「未查」。 |

已確認的決策就是約束。AI 只有在三種情況下能請求重開：當時的依據被證實是錯的、和 INTENT 衝突，或有使用者當時沒看到的不可逆代價。就算如此，也只提一次。

## 可選 Hooks

沒有 Hooks 時，要不要記錄全看 AI 每輪自己判斷。想多一層保險的話，`scripts/runtime.py` 提供一套要手動開啟的 Hook 協議，Claude Code 和 Codex 都能用：

- `UserPromptSubmit` 建立本輪並注入提醒與可直接執行的 `mark` 指令。
- `Stop`：AI 已標記 `updated`、`no_change`、`skipped` 或 `failed` 就放行；沒標記的話要求補跑一次，不會更多。
- `SessionStart` / `PostCompact` 提醒 AI 重讀 INTENT。

```bash
python skills/shared-work-state/scripts/runtime.py hook --project "/abs/path/to/project" --client claude
```

裝了 skill 不會開啟任何 Hook。要先在專案裡放一個內容為 `{"enabled": true}` 的 `.shared-work-state/config.json`，再自己到客戶端註冊，Hook 才會跑。腳本不改你的文件、不呼叫模型、不執行 Git、不連網，出錯時直接放行。完整協議在 [`references/hooks.md`](skills/shared-work-state/references/hooks.md)。

## 設計原則

- Claude Code 和 Codex 地位相同，誰主導由你決定。
- 紀錄只放意圖、成果和證據，推理過程不放。
- 維護時不出聲：不說「沒有要更新」，不多讀檔，也不為維護另開子代理。
- 決定由你做。AI 不替你確認、不擴大範圍，也不記密碼或權杖。
- Git 記錄實際改了什麼，STATE 記錄 AI 說它做了什麼，兩邊可以互相核對。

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
