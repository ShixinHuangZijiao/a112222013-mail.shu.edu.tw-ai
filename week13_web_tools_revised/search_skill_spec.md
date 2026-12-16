# 官方文件搜尋規格模組

目的：由程式執行 `build_search_task(search_query, scope)`，只準備搜尋規格，0次API。模型提出呼叫，程式檢查與執行，人核對來源。

輸入：`search_query`必須為字串，strip後1～80字元，不含換行、`://`或任何大小寫的`www.`；`scope`只能為Python或Streamlit。「不在範圍」及無效範圍一律ValueError停止。

輸出只有兩個欄位：`query`是strip後的原關鍵字；`allowed_domains`是純網域字串list。Python對應`docs.python.org`與`www.python.org`，Streamlit對應`docs.streamlit.io`。

錯誤處理：不擴充模型給的網站、不執行任意程式、不用eval；輸入不合格即停止。只有A成功才可進入第二階段搜尋。函式回傳規格不表示已搜尋或已取得答案。

工具協定：prepare_search的arguments是JSON字串；解碼後交給A。第二次請求帶回原始輸入、第一次完整output及同call_id的function_call_output。固定兩階段，禁止隱藏重試；引用來自url_citation，必須在A白名單內且出現在本次consulted_urls。

人工查核：程式只檢查來源鏈可對應。版本、網頁發布／更新日期、引文是否支持主張與資料不足，仍須在B表記錄。查詢時間不可當作網頁日期。
