# 第10週：Embedding與語意搜尋作業

已完成A排名函式、B四類問題與參數觀察、同一個Streamlit App、自己的文件、兩組參數的搜尋JSON與Notebook讀回。採老師允許的離線模式，**真實語意搜尋未測，0次API**。

Colab原連結：[我的第10週筆記本](https://colab.research.google.com/drive/1wXElwCQKIjyzE0M1qeKpQX-5Rif5bs8T)。已在原Colab完成並儲存；2026-12-11在Colab Python 3.13.18全部執行，16個程式格無錯誤，A自我檢查與兩份9-1讀回均通過。GitHub保存同一份從Colab讀回的Notebook。

## 檔案與來源

| 檔案 | 用途 |
|---|---|
| `生成式AI應用開發_第10週_…_學生版.ipynb` | 使用者提供的學生Notebook：A自我檢查、自己的邊界資料、已填B表、兩次9-1讀回與反思 |
| `student/app.py` | 老師提供的同一個App，只補A的`rank_chunks`，沒有另寫搜尋器 |
| `sample_data/` | 老師的3段範例文字與4個問題 |
| `my_data/實習說明會_cleaned_text.txt` | 第9週自己編寫的虛構公告清理結果，5段；與第9週保存檔內容相同 |
| `results/B1_offline.json`～`B4_offline.json` | B四類問題的實際App匯出資料 |
| `results/HW1_original_threshold0.json` | 原句、top_k=2、門檻0的第一份比較紀錄 |
| `results/HW2_original_threshold01.json` | 同一題、top_k=2、門檻0.1的第二份比較紀錄 |
| `results/HW3_paraphrase.json`、`HW4_outside.json` | 改寫與文件外問題的空結果 |
| `results/app_test_report.json` | AppTest操作、實際版本、輸出檔雜湊與核對結果 |

App來源為[老師教材week10](https://github.com/shuochenghu/115_1_GenAI-App-Development-Student/tree/main/week10)，取用版本 `c438af0e7dce2e0706a22e9d15cf656d623f07bd`。沒有複製教師答案。

## A與B

A依序算cosine、保留大於等於門檻的片段、以`dict(item)`複製保留來源、依分數降冪排序、取前top_k筆。與Notebook的A是同一份函式；原始片段未被修改。老師的固定自我檢查及額外邊界均通過：全部低於門檻、門檻等號、同分順序、top_k=0拒絕、原資料不變。

B採離線模式、top_k=2、門檻0.1：

| 問題 | 實際結果 | 原文判讀 |
|---|---|---|
| 活動地點在哪裡？ | chunk 0，1.000 | 原文支持「圖書館討論室」 |
| 這場讀書交流辦在哪個空間？ | 沒有 | 文件有答案；規則缺少改寫用詞，屬檢索不足 |
| 參加費用是多少？ | chunk 2，0.894 | 原文明寫費用尚未提供，不能填金額 |
| 火星的平均氣溫是多少？ | 沒有 | 整份文件沒談火星，證據不足 |

固定費用題，top_k由2改1、門檻固定0.1：兩次都只有chunk 2，因為top_k是上限，不會硬湊兩筆。真實語意欄為「未測」；沒有引用或冒用教師實測紀錄。

## 我的回家作業與執行紀錄（2026-12-11）

沿用第9週自己編寫的虛構「2027寒假實習說明會公告」，清理後文字共5段，保留在 `my_data/實習說明會_cleaned_text.txt`。來源不含真實個資，日期是公告中的虛構內容，不是本次作業繳交期限。

### 三類問題與兩組參數

全部是**離線關鍵字規則**，真實 Embeddings API **未測**，0次API。相似度不是答案正確率。

| 類型／參數 | 問題 | 實際取回 | 原文判讀 |
|---|---|---|---|
| 原句；top_k=2，門檻0 | 說明會的報名截止時間是什麼時候？ | chunk 2（1.000）、chunk 0（0.000） | chunk 2 寫「請於2026年12月2日中午12:00前」；chunk 0 只有標題，不能支持截止時間 |
| 同題；top_k=2，門檻0.1 | 說明會的報名截止時間是什麼時候？ | chunk 2（1.000） | 只改門檻，移除0分的標題。我選0.1作為本次離線例子的參數，不能視為通用語意門檻 |
| 改寫；門檻0.1 | 最後哪天中午以前要填表？ | 沒有 | 文件有截止日，但規則沒有「填表／最後哪天」；這是檢索不足，不能說原文沒答案 |
| 文件外；門檻0.1 | 台北101有多高？ | 沒有 | 文件完全沒談台北101，證據不足，不用常識補答 |

兩份參數比較JSON都由 App 實際傳給 `st.download_button` 的資料保存，沒有另寫搜尋器或手填分數。測試方式是本機 Streamlit AppTest，非真人瀏覽器點下載。上方兩個9-1讀回格，分別核對兩份檔案的片段原文位置、排序、門檻與筆數。

### 錯誤／邊界：有成功結果後送出空白

預期：拒絕空白問題，不能留下舊的搜尋結果與下載。實際：顯示「問題須有1到300字元」，`record`清空且不再提供下載資料。修正：重新填入原句問題再送出。重測：chunk 2與下載恢復。另測了清除結果及切換模式，舊資料都有清掉；改門檻時向量未重建。

### 選擇與限制

我沿用同一份實習公告，方便把來源位置和第9週清理結果逐字核對。本次確認「2026年12月2日中午12:00前」在原文件、清理後文字與chunk 2一致。門檻0.1可去掉本次例子的0分片段，但規則完全不認識改寫題，降門檻也不會使全零問題向量有方向。本次只證明排名、來源回查、參數與狀態流程，沒有驗證真實語意搜尋品質。

### 環境、未測與AI協助

本機 Python 3.11.1、Streamlit 1.63.0、OpenAI 2.49.0、python-dotenv 1.2.3。Notebook先在本機Jupyter kernel執行，再於2026-12-11在Colab Python3.13.18全部重跑，16格無錯誤。兩份9-1讀回分別顯示2段與1段。課程指定Python3.14未測。真實API、教師實測紀錄、雲端部署未測；老師列為本週非必做的向量資料庫與RAG不包含在這份作業。

使用 Codex 協助：完成A、整理B、以AppTest執行同一個App並保存下載資料、逐格執行Notebook與讀回核對、撰寫紀錄、準備Colab筆記本與GitHub提交。不是由本人逐項手動操作的紀錄。


## 本機啟動與Colab重跑

課程指定Python3.14；本次實測環境為Python 3.11.1（3.14未測）。在此資料夾執行：

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run student/app.py
```

預設離線，不需金鑰。自己的文件貼入文字框，以空白行分段。真實API是選用，需自行在`.env`或Colab Secrets設定，不要把金鑰寫進Notebook或推送到GitHub。

Colab可「全部執行」；模型API開關保持False。新增的載入格會下載本Repo已提交的兩份實際App匯出檔並核對SHA-256，再各自以老師9-1程式讀回；本機則優先使用`results/`。網路下載只讀取公開GitHub檔案，0次模型API。斷網時可把兩份JSON手動放在同層`results/`後重跑。
