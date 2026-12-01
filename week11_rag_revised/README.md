# 第11週｜RAG文件問答・修訂版App

流程：**找證據 → A組成context → 交給模型回答 → 核對來源**。本週只做自行建置的RAG。
搭配上層檔名含「RAG文件問答_課堂簡化版_修訂版」的學生／教師Notebook。原課堂簡化版（`week11_rag_simple/`）保留未改。

**第9～11週整合示範：**另有[完整上傳與RAG App](../week11_rag_integrated_revised/README.md)，可逐步查看文件抽取、清理、切塊、文件／問題向量、排名、context與回答。操作見[學生講義](../第11週_第09至11週整合RAG_App_操作與觀察講義_修訂版.md)；完整示範不增加必做TODO，本資料夾的A與作業要求維持原樣。

## 學生操作

1. 開啟學生Notebook，完成A的`build_context`並通過自我檢查。
2. 把同一個函式貼到`student/app.py`的同名函式；其他函式與畫面都已提供。
3. 先用預設的**離線模式**（0次API）：App用第10週的關鍵字規則找證據、A組context，並在「送出前預覽」顯示模型會收到的內容。離線不會產生回答。
4. 有金鑰後勾選「使用真實API」，問正常、資訊不足、文件外三種問題，各下載一份問答紀錄，再回原文核對。沒有API時，真實欄寫「未測」，或引用老師的實測紀錄（要標明來源）。

## 資料：直接接第10週

- 預設文字`sample_data/week09_cleaned_text.txt`與第10週修訂版完全相同（第9週`sample.txt`清理後的3段）。
- `sample_data/questions.json`是第10週同樣的4題（原句、改寫、資訊未提供、文件外），另加「好的回答應該」。
- 作業時把自己的文件貼進文件欄即可（空白行分段）。

## 安裝與啟動

沿用Windows／Python 3.14；直接依賴版本在`requirements.txt`。既有環境先確認，不要覆蓋原本的`.venv`。

```powershell
cd week11/week11_rag_revised
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run student/app.py
```

- 教師版改成`teacher/app.py`。從Repo根目錄啟動也可以；範例檔與`.env`依App位置讀取。
- 部署是選做，步驟沿用[第7週起Git指南](../../week07/生成式AI應用開發_第07週_Git實作教材_學期共用Repo版.md)。Colab只執行Notebook，不架Streamlit。

## 金鑰：本機、Streamlit Cloud與Colab都能執行

App用`read_setting`讀設定：**平台Secrets優先，沒有時讀環境變數；`.env`在啟動時載入**。同一份程式不用改，本機與Cloud都能跑。

| 執行位置 | 金鑰放哪裡 | 說明 |
|---|---|---|
| 本機App與Notebook | 本資料夾的`.env`（由`.env.example`複製） | 學生版、教師版與Notebook共用。也可放`student/`或`teacher/`的`.env`；兩處都有時以本資料夾的為準 |
| Streamlit Cloud | App設定的**Secrets** | 格式見`student/.streamlit/secrets.example.toml` |
| Colab Notebook | Colab的Secrets，並授權Notebook | 只跑Notebook |

部署到Streamlit Community Cloud時：Main file path填`week11/week11_rag_revised/student/app.py`（依自己Repo的實際路徑）；入口同層已附`requirements.txt`；在Advanced settings → Secrets貼上：

```toml
OPENAI_API_KEY = "你的金鑰"
OPENAI_MODEL = "gpt-5.4-mini"
OPENAI_EMBEDDING_MODEL = "text-embedding-3-small"
```

真正的`.env`與`secrets.toml`都不要提交到GitHub。

## App怎麼運作

| 模式 | 做什麼 | 請求次數 |
|---|---|---|
| 離線（預設） | 第10週關鍵字規則找證據 → A組context → 顯示送出前預覽 | 0次 |
| 真實API | 文件各段與問題1次Embedding → `rank_chunks`排名 → A組context → 1次Responses；沒有證據時直接回不足句，不呼叫模型 | 每題最多2次 |

- 規則放instructions，問題與context放input；答案要標`[來源n]`。
- 回答回來用`check_answer`核對：有標來源、承認資訊不足、引用了不存在的來源、沒有標來源四種判斷。這只看格式，內容仍要回原文確認。
- 按「找證據並回答」才處理；每次送出先清掉舊結果，失敗時畫面顯示錯誤、不留舊答案。重跑畫面或下載不會再呼叫API。
- A還沒完成時，App會停在第一步，不送付費請求。
- 下載的`rag_record.json`含模式、問題、參數、取回片段、context、回答與核對結果；不含金鑰或向量。
- 下載後把`rag_record.json`放到Notebook所在的資料夾（Colab拖進左側「檔案」窗格），執行10-1讀回格：檢查context裡每個`[來源n]`都是取回的證據原文。第二份起檔名若是`rag_record (1).json`，改格內的path。0次API。

為了讓流程簡單直線，每次送出都重新向量化文件；正式服務會保存文件向量，查詢時只向量化新問題。

## 教師實測紀錄（給沒有API的同學）

老師課前在Notebook第7-1節開啟`RUN_REAL_RAG`實跑，再開啟第8節的`SAVE_TEACHER_RECORD`，會在Notebook資料夾存下`teacher_rag_record.json`（日期、模型、每題的片段、回答與核對結果，不含金鑰與向量）。把這個檔案發給學生，放在Notebook所在資料夾即可讀取。學生在B表要標明「教師實測紀錄」。本資料夾不附這個檔案，因為它必須是真實執行的結果。

## 練習與作業

- A是唯一的程式實作；B是四種問題的人工判讀（檢索問題、生成問題、引用不支持、合理的資訊不足）。
- 課後45～60分鐘：換一份合法小文件；交學生Notebook、App、原文件、三份問答紀錄JSON與README。**不交金鑰或`.env`**。三題最多6次API。
- 評量40／30／20／10：A與來源、B與回答、錯誤修正、可重現與反思。不需要部署或向量資料庫。

## 重建與驗證

教師重建與檢查（Repo根目錄）：

```powershell
python -X utf8 scripts/build_week11_revised.py
python -X utf8 scripts/verify_week11_revised.py
```

重建會讀取第10週修訂版的資料、問題與三個函式，產生雙版Notebook／Markdown、雙版App、範例資料與設定範本；不覆蓋本README與教師導讀，也不呼叫API。已測與未測範圍見[教師導讀](../第11週_課堂簡化版修訂版_教師導讀與修訂紀錄.md)。

OpenAI代管的File Search只在Notebook第12節做概念比較，本App不包含。官方說明：[Retrieval](https://developers.openai.com/api/docs/guides/retrieval)、[Responses](https://developers.openai.com/api/docs/guides/text)、[File Search](https://developers.openai.com/api/docs/guides/tools-file-search)。

---

## 我的作業紀錄（第 11 週）

**自行建置 RAG 的限制（3～5 句）：**這個 App 每次送出都重新向量化整份文件，文件一大就會變慢又花錢。門檻是固定數字，調太高會把有答案的片段擋掉（門檻 0.6 時就把報名截止那段擋掉了），調太低又會把不相關的片段一起送給模型。`check_answer` 只看格式：模型說「無法確認」卻附上來源標籤時，會被判成「有標來源」，所以格式通過不等於內容正確，一定要回原文核對。另外每次只看前 top_k 段，答案分散在很多段時可能漏掉。

### 檔案

| 檔案 | 內容 |
|---|---|
| `生成式AI應用開發_第11週_…_學生版.ipynb` | 從 Colab 下載的學生 Notebook：A 自我檢查通過、9-1 B 紀錄表、10-1 讀回結果 |
| `student/app.py` | 只填入 A 的 `build_context`，其餘是老師提供的程式 |
| `my_data/實習說明會公告_第9週清理後文字.txt` | 作業文件：第 9 週自己寫的虛構實習說明會公告（清理後文字，空白行分 5 段） |
| `results/B1～B5_*.json` | B 表：內建文件 4 類問題＋參數比較的問答紀錄 |
| `results/HW1～HW5_*.json` | 回家作業：正常、資訊不足、文件外、門檻邊界與重測的問答紀錄 |

### 環境與請求次數

- 模式：真實API（本機 App，2026-12-01）；模型 `gpt-5.4-mini`，Embedding `text-embedding-3-small`。
- 版本：Python 3.11.1、streamlit 1.63.0、openai 2.49.0、python-dotenv 1.2.3（課程指定的 3.14 本機尚未安裝）。
- 啟動：在本資料夾執行 `python -m streamlit run student/app.py`；金鑰放在本資料夾的 `.env`（已列入 `.gitignore`，未提交）。
- **真實 API 請求數：約 17 次**＝B 表 9 次（4 題＋參數比較，有證據的題目各 2 次、火星題 1 次）＋作業 8 次（正常 2、資訊不足 2、文件外 1、門檻 0.6 邊界 1、重測 2）。另外 B 表火星題操作時有一次點擊可能誤觸重送，**可能多 1 次 Embedding**，無法確認，照實記錄。

### 回家作業：三種問題（文件：實習說明會公告，top_k=2、門檻 0.2）

| 類型 | 問題 | 取回的片段（分數） | 回答 | 核對與人工判讀 |
|---|---|---|---|---|
| 正常 | 說明會的報名截止時間是什麼時候？ | chunk 2（0.490）、chunk 3（0.397） | 說明會的報名截止時間是2026年12月2日中午12:00前。[來源1] | 有標來源。**日期核對**：原文 chunk 2「請於2026年12月2日中午12:00前」，一字不差；[來源1] 確實是 chunk 2，引用與原文相符 |
| 資訊不足 | 實習的薪資是多少？ | chunk 3（0.508）、chunk 1（0.437） | 根據目前文件，無法確認這個問題。[來源1][來源2] | 內容正確：原文只寫「薪資與工作地點以企業現場公布為準」，模型沒有編造金額。但回答附了來源標籤，`check_answer` 判成「有標來源」而不是「承認資訊不足」→ 格式判斷的邊界，要人工判讀 |
| 文件外 | 台北101有多高？ | 沒有（全部低於 0.2） | 根據目前文件，無法確認這個問題。 | 承認資訊不足；沒有證據所以沒有呼叫回答模型，也沒有用常識補答 |

**10-1 讀回（在 Colab 執行，2026-12-01）：**三份紀錄都上傳到 Colab，依 10-1 的說明把第二份起的檔名改成 `rag_record (1).json`、`rag_record (2).json`，修改格內的 path 後各執行一次：

| 紀錄 | Colab 檔名 | 10-1 輸出 |
|---|---|---|
| HW1 正常 | `rag_record.json` | 實際下載檔回查通過：context有 2 段，都來自取回的證據 |
| HW2 資訊不足 | `rag_record (1).json` | 實際下載檔回查通過：context有 2 段，都來自取回的證據 |
| HW3 文件外 | `rag_record (2).json` | 實際下載檔回查通過：context有 0 段，都來自取回的證據（沒有證據，所以 0 段、未呼叫回答模型） |

10-1 格一次只保留最後一次的輸出，所以跑完後把 path 改回老師原本的 `rag_record.json` 再執行 HW1 並存檔；Notebook 上看到的是 HW1 的結果，HW2、HW3 的輸出記錄在上表。

### 錯誤或邊界：檢索門檻太高

1. 輸入：同一份文件、同一題「說明會的報名截止時間是什麼時候？」，門檻從 0.2 調到 0.6。
2. 預期：最相關的 chunk 2 分數只有 0.490，低於 0.6，應該找不到證據。
3. 實際：「沒有找到證據」，回答「根據目前文件，無法確認這個問題。」（HW4，只花 1 次 Embedding，沒有呼叫回答模型）。文件明明有答案，這是**檢索**問題，不是生成問題。
4. 修正：門檻調回 0.2。
5. 重測：取回 chunk 2、chunk 3，回答「2026年12月2日中午12:00前。[來源1]」，正確（HW5）。

### B 表重點（詳見 Notebook 9-1）

- 改寫題「這場讀書交流辦在哪個空間？」：第 3 節離線關鍵字規則找不到證據，真實 Embedding 取回 chunk 0（0.684），答案正確 → 離線失敗是檢索問題。
- 費用題與火星題都正確承認資訊不足，沒有補造。
- 參數比較：原句 top_k 2→1，context 從 2 段變 1 段，只留相關的 chunk 0，答案不變。

### 未測項目

整合 App（`week11_rag_integrated_revised`，非必做）、Colab 第 7 節真實示範（改用 App 真實 API）、部署、Python 3.14、選做的提示注入測試。

### AI 協助

使用 Claude（Claude Code）：在本機啟動 App 並在瀏覽器實際操作 B 表與作業共 10 筆真實 API 問答、下載並讀回紀錄、在 Colab 填寫 B 紀錄表與執行 10-1、整理本紀錄。A 的 `build_context` 先前在 Colab 完成並通過自我檢查。金鑰由我自己貼進 `.env`。
