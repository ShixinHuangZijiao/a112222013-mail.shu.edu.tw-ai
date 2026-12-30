# 第14週 B 紀錄表：Agent 的路徑與原文核對

## 執行來源與限制

- 日期：2026-12-30；學生 App 的 A 已完成，教師原有 8 筆檢查通過。
- 本表的步驟紀錄來自同一個學生 App 的 Streamlit AppTest，OpenAI 回應與 HTTP 回應以明確標示的測試替身注入。**真實模型：未測，0 次真實 API。** 因沒有可用金鑰，不將模擬回答寫成真實答案。兩份模擬紀錄在 `../results/`，模型欄為 `OFFLINE_SIMULATED_NOT_OPENAI`。
- 另獨立打開 Streamlit 官方文件核對正常題。這是人工／資料來源核對，不是 Agent 真實網路搜尋的證據。

## B1 正常題：st.stop()

問題：Streamlit 的 `st.stop()` 呼叫之後，後面寫的 Python 指令還會執行嗎？請找官方依據。

| 輪次 | 模擬模型選擇 | 實際程式處理（測試替身） | 為何下一步這樣選 |
|---|---|---|---|
| 1 | `search_official`，Streamlit / `Streamlit st.stop execution` | A 放行、返回候選 s1 | 摘要只是線索，不能直接作證 |
| 2 | `read_official_page`，s1 | A 放行、HTML 解析出短原文 | 已有能回答的文件內容，不需再搜 |
| 3 | 回答 | `answered`，引用 s1；答案檢查通過 | 停止，避免多餘請求 |

原文核對（獨立來源）：[Streamlit API 文件 — st.stop](https://docs.streamlit.io/develop/api-reference/execution-flow/st.stop) 說明：`Streamlit will not run any statements after st.stop().` 支持「停止後的敘述不會執行」。模擬紀錄的 s1 亦包含這一句；原文回查與答案一致。但本次模型沒有真的搜尋或產生該答案。

- 模擬計數：4 次 Responses（3 次模型、1 次搜尋）、1 次模擬 HTTP。真實 API 0 次。
- 真實 Agent 結果與路徑：未測。

## B2 可能不足題：Python 4.0 發布日期

問題：Python 官方文件是否已公布 4.0 版確切發布日期？

| 輪次 | 模擬模型選擇 | 實際程式處理（測試替身） | 為何下一步這樣選 |
|---|---|---|---|
| 1 | `search_official`，Python / `Python 4.0 release date official` | A 放行，測試情境沒有候選 | 不能把未找到當成官方從未公布 |
| 2 | `search_official`，Python / `Python 4.0 release schedule roadmap` | A 放行，測試情境仍無候選 | 搜尋已達兩次上限 |
| 3 | 回答 | `insufficient`，空引用 | 缺少已閱讀的原文，不能提供確切日期 |

原文核對：此模擬情境沒有登記候選頁面或讀到原文，不能宣稱 Python 官方沒有公告；真正的官方發布資訊尚未由本 App 驗證。模擬計數：5 次 Responses（3 次模型、2 次搜尋）及 0 次模擬 HTTP；真實 API 0 次。真實 Agent 結果與路徑：未測。

## 邊界處理與重測（離線 AppTest）

| 情境 | 預期與實測 | 處理 |
|---|---|---|
| 第三次搜尋 | `search_limit`，沒有第三次搜尋；整題 6 次模擬 Responses | 程式先數已執行搜尋，再執行工具；達上限就關工具、讓模型回答 |
| 一模一樣的搜尋 | `repeated_action`，沒有再次呼叫搜尋；4 次模擬 Responses | 將工具名稱及排序後參數作為唯一鍵 |
| 結果畫面重新執行 | AppTest rerun 模擬請求數不增加 | 只有表單提交執行 Agent |
| 下載紀錄 | 擷取原 App 交給 download_button 的 JSON，與 session_state 逐筆相等 | 用教師 Notebook 的 9-1 檢查讀回 |

反思：模型決策與程式安全規則要分開；A 必須先於工具執行，避免先花費再停。搜尋摘要不能取代官方內容，格式通過也不等於回答正確。讀取失敗時只說本次讀不到。本次未使用付費 API，不足以評估模型選擇、搜尋品質、實際 API 版本或連線問題。

## 真實測試（待執行，不預填）

| 題目 | 模式 | 真實路徑 | 引用與核對 | JSON |
|---|---|---|---|---|
| 正常題 | 未測 | 待 App 真實執行 | 待核對 | 待下載 |
| 可能不足題 | 未測 | 待 App 真實執行 | 待核對 | 待下載 |
