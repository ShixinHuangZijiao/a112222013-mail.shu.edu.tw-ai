# 第13週：Tool Calling與官方文件查核作業

已完成A、同一學生App的離線與真實API測試、正常與可能不足兩題、B來源日期查核、兩份App匯出紀錄及Colab15-1讀回。固定兩階段，不增加另一套搜尋器。

原Colab：[第13週學生Notebook](https://colab.research.google.com/drive/1kAUzbQ7EfNX9rXlbL_mo0BLNx4PmMo_V)。最終Notebook保存Colab實際執行輸出；兩筆原Notebook測試也另存保留。

## 檔案與老師要求對照

| 要求 | 證據 |
|---|---|
| A輸入檢查與搜尋規格 | Notebook與student/app.py使用相同A；只回傳query與allowed_domains |
| 同一個App | 老師week13/student/app.py只替換A，其餘API、來源、狀態與下載流程未改 |
| 正常與可能不足兩題 | questions.json，兩題均選Python，無個資或機密 |
| 兩份App查核紀錄與15-1 | results/app_normal.json、results/app_insufficient.json；正常與不足各讀回一份 |
| B來源、日期、版本與引用支持 | [來源查核紀錄.md](來源查核紀錄.md)，並填入Notebook第14節 |
| 錯誤修正與重測 | B表、results/app_test_python314.json、results/app_test_colab.json |
| Skill-like模組規格 | [search_skill_spec.md](search_skill_spec.md) |
| 執行模式、版本、API次數、限制與反思 | 本README與Notebook作業紀錄 |

## 實際環境與驗證

本機使用獨立Python **3.14.11**，streamlit **1.63.0**、openai **2.49.0**、python-dotenv **1.2.3**。環境建在工作資料夾，沒有覆蓋其他週的虛擬環境。Colab使用平台Python **3.13.18**及相同三個套件版本。

本機AppTest驗證A契約、兩個官方範圍、strip、空白、網址大小寫、換行、81字、非字串、無效scope；App另測有效離線提案、網址錯誤與修正、不在範圍、空白／301字、清除結果，均通過，0次API。

Colab在Notebook執行同一學生App的AppTest，不啟動Streamlit網頁伺服器。兩題經實際OpenAI client跑完固定兩階段，非模擬回應；JSON保存App實際傳給st.download_button的資料。成功後rerun不重新請求，成功後再送空白清除舊結果及下載。

瀏覽器補測已完成：內建瀏覽器實際操作原App，13項離線／預檢及正常、不足兩題真實搜尋通過。引用按鈕可開官方新分頁；兩份JSON確實由瀏覽器下載並通過來源鏈檢查。Main menu Rerun後再次下載與原檔逐byte相同；表單改字不自動搜尋，成功後送空白會清除答案、引用與下載。最後已關閉API。見results/browser_test.json及browser_normal.json／browser_insufficient.json。原App程式未變更，沒有使用回放或假答案。

## 安裝與啟動

使用Python3.14，在本資料夾執行：

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\python.exe -X utf8 -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -m streamlit run student/app.py
```

本機金鑰放同層.env（參考.env.example）或環境變數；Colab使用Secrets。真正金鑰與.env不提交。App預設API關閉，離線只顯示你填的scope／search_query對應搜尋規格。

離線驗證執行`python verify_app.py`，0次API。真實驗收只在Notebook手動開啟RUN_APP_API_TEST後執行，交付時預設False。已有成功匯出檔會讀回，不自動重試。

## 來源判讀與結果

正常題找到Python3.10.0在2021-10-04發布，以及3.10新增match／case的官方依據。API引用標題為3.10.21，人工開原頁時為3.10.22，差異保留在B，不修改原JSON。

不足題承認引用無法支持「所有程式至少快20%」。這是本次來源不足以支持該保證，不是證明任何程式都沒有加速；延伸效能因素標為推論，沒有自己的benchmark。B逐一核對網頁日期與引用，查詢UTC時間不當成網頁日期。

## API次數與usage

| 批次 | Responses | 完成的web_search | 備註 |
|---|---:|---:|---|
| 原Notebook已有兩筆（09:52 UTC） | 4 | 2 | notebook_original_1／2.json，沒有重送 |
| 本次App兩題（10:17 UTC） | 4 | 2 | 各2次Responses＋1次搜尋；無重試 |
| 離線、一般rerun與15-1讀回 | 0 | 0 | 不新增模型請求 |
| 瀏覽器補測兩題（10:46／10:47 UTC） | 4 | 2 | 真實點擊送出與下載，無重試 |
| 上述有紀錄的合計 | 12 | 6 | 不推算帳號其他歷史使用 |

App正常題兩次Responses的total_tokens為455、8876；不足題為455、9071。完整usage原樣保留，搜尋工具另有費用，未把token數換算成固定金額。

## 限制、來源與AI協助

只支援Python／Streamlit官方文件；模型仍可能錯分scope或提出引用不支持的推論，來源鏈檢查通過不等於內容完全正確。沒有做效能benchmark、MCP、部署或第14週多工具迴圈，這些不是本週基本作業。

教材取自[老師week13](https://github.com/shuochenghu/115_1_GenAI-App-Development-Student/tree/main/week13)，版本e8d32fd。沒有複製教師答案；A沿用使用者已完成版本，其餘函式未改。

Codex協助：讀講義、沿用A、在Python3.14及Colab執行AppTest、保存實際匯出資料、開官方原頁核對、填B、完成15-1與README、同步Colab及GitHub；另以瀏覽器完成真實送出、引用按鈕、下載與狀態測試。這是Codex操作紀錄，未冒稱學生本人操作。

