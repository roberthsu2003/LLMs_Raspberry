[課程總覽](../../../../README.md) › [Functions 總覽](../../README.md) › [自訂模型](../../06_自訂模型Pipe.md) › 履歷表單助手

# 履歷表單助手

人資部門有固定的 Word 履歷表，但應徵者常漏填欄位。這個 **自訂模型（Pipe）** 會用對話逐項詢問，資料齊全後填入 Word 範本並下載。

**本章導覽** ｜ [處理流程](#處理流程) ｜ [選擇版本](#選擇版本) ｜ [步驟](#步驟) ｜ [檔案說明](#檔案說明) ｜ [常見問題](#常見問題)

## 處理流程

![收集資料、填入 Word 範本並下載的六個步驟](../../images/resume-flow.svg)

Word 範本中的 `{{ name }}` 稱為 **佔位符（Placeholder）**。程式會把它換成實際資料，其餘版面維持不變。

## 選擇版本

| 版本 | 程式 | 適合情境 | 說明文件 |
| --- | --- | --- | --- |
| Gemini | [resume_assistant_pipe.py](./resume_assistant_pipe.py) | 用測試資料練習，希望回應較快 | [Gemini 版說明](./注意事項.md) |
| Ollama | [resume_assistant_ollama_pipe.py](./resume_assistant_ollama_pipe.py) | 使用本機模型，資料留在自己的主機 | [Ollama 版說明](./注意事項_ollama.md) |

> 履歷含有身分證字號與聯絡方式。練習時只使用虛構資料。處理真實資料時，請使用 Ollama 版，並確認模型名稱結尾不是 `-cloud`。

## 步驟

1. 下載 [template_form.docx](./template_form.docx)，並傳到 Raspberry Pi。
2. 在檔案所在的資料夾執行下列指令，把範本放進容器。

   ```bash
   docker cp template_form.docx open-webui:/app/backend/data/uploads/template_form.docx
   ```

3. 確認檔案已放入。

   ```bash
   docker exec open-webui ls -l /app/backend/data/uploads/template_form.docx
   ```

4. 在 Open WebUI 新增函式，名稱填入 `履歷表單助手`。
5. 貼上所選版本的完整程式碼並儲存。
6. 點選齒輪圖示。Gemini 版填入金鑰，Ollama 版確認模型名稱。
7. 啟用函式，並在聊天畫面選擇這個模型。
8. 貼上下方的測試資料。

```text
我叫王小明，身分證 A123456789，電話 0912-345-678，Email: wang@example.com，男性，未婚。
學歷：台灣大學資訊工程系，2020 年畢業。程式語言會 Python、JavaScript。
曾在範例科技擔任軟體工程師 2 年，負責系統開發與維護。
溝通能力優秀，團隊協作良好，問題解決優秀，領導能力普通，學習能力優秀。
同意所有聲明，簽名人王小明，日期填今天。資料已齊全，請產生表單。
```

**預期結果**：瀏覽器下載 `履歷表_王小明.docx`。開啟後確認姓名、學歷、工作經驗與五項自我評估都已填入。

> AI 可能填錯欄位。送出文件前，請由本人逐項核對。

[↑ 回到本章導覽](#履歷表單助手)

## 檔案說明

| 檔案 | 用途 |
| --- | --- |
| [template_form.docx](./template_form.docx) | 兩個版本預設使用的範本 |
| [template_form_jinja2.docx](./template_form_jinja2.docx) | 進階範本，示範用 `{% if %}` 依條件顯示勾選符號 |
| [檔案存取與掛載](./檔案存取與掛載.md) | 把自己的範本放進容器，以及選擇存放位置 |

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 找不到範本 | 重新執行步驟 2 與步驟 3，確認路徑和檔名 |
| 只持續對話，沒有產生檔案 | 輸入 `資料已齊全，請產生表單` |
| 顯示已產生，但沒有下載 | 檢查瀏覽器是否封鎖此網站的自動下載 |
| `Expected an expression` | 範本中有空白的 `{{ }}`，請用 Word 開啟並刪除 |
| 某個欄位一直空白 | 範本的佔位符名稱必須與程式中 `FIELDS` 的名稱完全相同 |

[⬅️ 台北市 YouBike 查詢](../台北市youbike即時查詢.md) ｜ [🏠 回總覽](../../README.md)
