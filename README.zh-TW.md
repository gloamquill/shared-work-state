<div align="center">

# Shared Work State

**在不同對話、不同 AI 之間交接工作，不再遺失脈絡。**

一個適用於 Claude Code 與 Codex 的 skill：在專案裡維護幾份純 Markdown 紀錄，<br>
讓下一個對話（或下一個 AI）知道你要什麼、做到哪裡、哪些事已經拍板。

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
- [語言版本](#語言版本)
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
├── AGENTS.md              # 共用規則，Codex 會自動讀取
├── CLAUDE.md              # @AGENTS.md，讓 Claude Code 讀同一份規則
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

## 語言版本

skill 有兩個版本，規則完全相同，差別只在 AI 讀到的指令和產生的紀錄用哪種語言。兩個版本的 skill 名稱都是 `shared-work-state`，所以只要裝其中一個。

| 版本 | 外掛名稱 | skill 資料夾 |
|---|---|---|
| English | `shared-work-state` | [`plugins/shared-work-state/skills/shared-work-state`](plugins/shared-work-state/skills/shared-work-state) |
| 简体中文 | `shared-work-state-zh` | [`plugins/shared-work-state-zh/skills/shared-work-state`](plugins/shared-work-state-zh/skills/shared-work-state) |

## 安裝

### Claude Code 外掛市集（推薦）

不用 clone，更新也是原地完成：

```text
/plugin marketplace add gloamquill/shared-work-state
/plugin install shared-work-state-zh@shared-work-state
```

想用英文版，就改裝 `shared-work-state@shared-work-state`。

要更新時：

```text
/plugin marketplace update shared-work-state
```

在終端機裡用 `claude plugin marketplace add …` 和 `claude plugin install …` 效果一樣。

### Claude Code 手動安裝

把其中一個版本的 skill 資料夾複製到個人 skills 目錄：

```bash
git clone https://github.com/gloamquill/shared-work-state.git
cp -r shared-work-state/plugins/shared-work-state-zh/skills/shared-work-state ~/.claude/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
Copy-Item -Recurse shared-work-state\plugins\shared-work-state-zh\skills\shared-work-state "$HOME\.claude\skills\"
```

只想在某個專案裡用，就改複製到 `<專案>/.claude/skills/`。想用英文版，把路徑裡的 `plugins/shared-work-state-zh` 換成 `plugins/shared-work-state`。

### Codex

Codex 會在 `~/.agents/skills/`（所有專案）和 repo 裡的 `.agents/skills/`（只限該專案）找 skill。把其中一個版本複製過去：

```bash
git clone https://github.com/gloamquill/shared-work-state.git
mkdir -p ~/.agents/skills
cp -r shared-work-state/plugins/shared-work-state-zh/skills/shared-work-state ~/.agents/skills/
```

```powershell
# Windows (PowerShell)
git clone https://github.com/gloamquill/shared-work-state.git
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse shared-work-state\plugins\shared-work-state-zh\skills\shared-work-state "$HOME\.agents\skills\"
```

也可以請 Codex 內建的安裝器代勞：

```text
$skill-installer install https://github.com/gloamquill/shared-work-state/tree/main/plugins/shared-work-state-zh/skills/shared-work-state
```

Codex 會自動載入新的 skill，沒出現的話重新啟動一次。

### 需求

- skill 本身就是 Markdown，不用再裝別的。
- Hook 腳本是可選的，需要 Python 3.10 以上，只用標準函式庫。

## 使用

### 在專案裡開啟

| 客戶端 | 輸入 |
|---|---|
| Claude Code（外掛安裝） | `/shared-work-state-zh:shared-work-state` |
| Claude Code（手動安裝） | `/shared-work-state` |
| Codex | `$shared-work-state`（或從 `/skills` 選） |

英文版的外掛名稱沒有 `-zh`，所以在 Claude Code 裡是 `/shared-work-state:shared-work-state`。

第一次用時，AI 會照內建範本建立 `AGENTS.md`、`CLAUDE.md` 和 `docs/work-state/`。專案原本就有規則的話，會合併進去，不會蓋掉。

之後就不用再手動呼叫。Codex 會自己讀 `AGENTS.md`，Claude Code 透過 `CLAUDE.md` 讀到同一份規則，所以每次開新對話，兩邊都照同樣的規則做事。

還沒開啟時，如果專案很大、看起來要跨好幾次對話，AI 可能會提議開啟，然後等你回答。臨時的問答不會觸發。你拒絕過一次，同一個專案就不會再問。

### 常用指令範本

在 Claude Code 和 Codex 裡用法一樣：

| 目的 | 範例 |
|---|---|
| 開始一個專案 | `/shared-work-state`（或 `$shared-work-state`）`建立共享紀錄。目標是三月前把帳務服務遷移到 Postgres。` |
| 保存進度 | `更新現狀` |
| 新對話接續 | `我們做到哪了？先從共享紀錄複述一下再繼續。` |
| 交接給另一個 AI | `我要換到 Codex 了，確認 STATE 和 INTENT 都是最新的。` |
| 記錄決定 | `決定：保留 REST，不做 GraphQL。記下來。` |
| 要求檢查 | `檢查 src/billing/ 裡有沒有危險的假設。記成線索，不要改。` |
| 跳過一輪 | `這輪不記錄。` |

一個典型的交接流程：你在 Claude Code 裡工作，說一句「更新現狀」，關掉對話；在同一個 repo 打開 Codex，問「我們做到哪了？」。Codex 會讀 `AGENTS.md`，再讀 INTENT 和 STATE，從同一個地方接著做。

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

裝了 skill 不會開啟任何 Hook，要完成下面三步才會跑。腳本不改你的文件、不呼叫模型、不執行 Git、不連網，出錯時直接放行。完整協議在 [`references/hooks.md`](plugins/shared-work-state-zh/skills/shared-work-state/references/hooks.md)。

1. 在專案根目錄建立 `.shared-work-state/config.json`，內容為 `{"enabled": true}`。
2. 把 `/.shared-work-state/runtime/` 加進專案的 `.gitignore`。
3. 照下面的範例在客戶端註冊 Hook。路徑都用絕對路徑，`SKILL_DIR` 換成 skill 的安裝位置，`PROJECT_ROOT` 換成專案根目錄。

### Claude Code

寫在專案的 `.claude/settings.json`（或 `~/.claude/settings.json`）：

```json
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "PostCompact":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }],
    "StopFailure":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client claude", "timeout": 3 }] }]
  }
}
```

### Codex

寫在專案的 `.codex/hooks.json`（或 `~/.codex/hooks.json`）。Codex 要你先用 `/hooks` 審核並信任之後，才會執行。

```json
{
  "hooks": {
    "SessionStart":     [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "PostCompact":      [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "UserPromptSubmit": [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "Stop":             [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }],
    "Interrupt":        [{ "hooks": [{ "type": "command", "command": "python \"SKILL_DIR/scripts/runtime.py\" hook --project \"PROJECT_ROOT\" --client codex", "timeout": 3 }] }]
  }
}
```

接好之後，兩邊都要實際試一次：提醒有出現、正常的一輪不會補跑、漏了維護只補跑一次。

## 設計原則

- Claude Code 和 Codex 地位相同，誰主導由你決定。
- 紀錄只放意圖、成果和證據，推理過程不放。
- 維護時不出聲：不說「沒有要更新」，不多讀檔，也不為維護另開子代理。
- 決定由你做。AI 不替你確認、不擴大範圍，也不記密碼或權杖。
- Git 記錄實際改了什麼，STATE 記錄 AI 說它做了什麼，兩邊可以互相核對。

## 開發

```text
.
├── .claude-plugin/marketplace.json     # 列出兩個版本
└── plugins/
    ├── shared-work-state/              # 英文版
    │   ├── .claude-plugin/plugin.json
    │   └── skills/shared-work-state/
    │       ├── SKILL.md
    │       ├── assets/templates/       # AGENTS / INTENT / STATE / DECISIONS / LEADS
    │       ├── references/             # 首次建立說明 + Hook 協議
    │       ├── scripts/runtime.py      # 可選 Hook 腳本（僅標準函式庫）
    │       └── tests/                  # 以模擬事件執行的單元測試
    └── shared-work-state-zh/           # 簡體中文版，結構相同
```

在 skill 資料夾裡執行測試：

```bash
cd plugins/shared-work-state-zh/skills/shared-work-state
python -B -m unittest discover -s tests -v
```

修改規則時，兩個版本要一起改，保持同步。歡迎提出 Issue 與 Pull Request。

## 授權

[MIT](LICENSE)
