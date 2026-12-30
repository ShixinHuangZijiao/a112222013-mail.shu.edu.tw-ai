# 第14週｜Agent 基礎與工作流程（學生版作業）

使用 [教師原版第14週](https://github.com/shuochenghu/115_1_GenAI-App-Development-Student/tree/main/week14)，版本 `0c04f71`。依規格只完成 Notebook 第5節和原 App 的 `stop_reason`；保留老師的其他程式及 8 個檢查情境，未取用教師解答。未改動其他週或期末 Plan B 專案。

## 交件狀態

| 項目 | 狀態 |
|---|---|
| 學生 Notebook、A 自我檢查 | 完成，8/8 |
| 同一個原版 App | 完成，A 與 Notebook 一致 |
| 第4節離線 Agent 循環結果 | 完成 |
| 自訂正常與可能不足兩題 | 已用 AppTest 執行離線模擬，0 次真實 API |
| 兩份真實 agent_record.json、真實 B 紀錄 | **未測；此環境沒有使用者的可用 API 金鑰** |
| 兩份模擬下載 JSON 與 9-1 讀回、B 表 | 完成；只證明程式流程，不代表模型真實回答 |
| 搜尋達上限／重複動作／rerun、下載驗證 | 完成離線測試 |

依本週教材，缺額度時可交 A 與第4節離線結果，真實欄位照實填未測。本版另附模擬證據供重測，不冒充真實紀錄。老師要求的真實紀錄需在金鑰可用後從 App 實際取得。

## 如何重現

在 `week14/` 目錄開啟 Notebook（全部 API 開關預設 False）。老師指定 Windows／Python 3.14；本次環境為 Linux／Python 3.12.16，依 `week14_agent_lite/requirements.txt` 安裝全部指定版本；Python 3.14、Colab與雲端並未實測。因雲端環境限制 Jupyter kernel socket，所有 Notebook 程式格按原順序於同一 Python 3.12 程序執行並保存實際 stdout；非 Colab 的執行證據。

```powershell
cd week14_agent_lite
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run student/app.py
```

預設離線按執行會顯示 A 的 8 筆通過，0 次 API。額外的程式流程測試（在 `week14` 執行）：`python verify_app_offline.py`。使用測試替身、不連網。輸出位於 `results/`。B 表位於 `week14_agent_lite/B紀錄表.md`。

## 真實測試待補流程

1. 將 `.env.example` 複製為 `.env`，由本人填入自己的 OPENAI_API_KEY，切勿傳到 GitHub。App 或 Colab 可用 Secrets。不要把真實金鑰貼在對話或 Notebook。
2. 啟動同一個 App，勾選「啟用真實API」。每次僅提交一題：
   - 正常：Streamlit 的 st.stop() 呼叫之後，後面寫的 Python 指令還會執行嗎？請找官方依據。
   - 可能不足：Python 官方文件是否已公布 4.0 版確切發布日期？
3. 各自下載 `agent_record.json`，分別保存，開 Notebook 第9-1節讀回，各自看實際原文填 B；兩題最多各 6 次 Responses（合計最多 12 次），不自動重試。

AI 協作揭露：以 ChatGPT／Codex 協助實作 A、執行 AppTest、整理 B、核對官方來源及讀回輸出；不是本人逐項手動操作的紀錄。尚未核實老師表單繳交狀態。
