[課程總覽](../../../../README.md) › [Functions 總覽](../../README.md) › [履歷表單助手](./README.md) › Ollama 版說明

# 履歷表單助手：Ollama 版說明

本文說明 [resume_assistant_ollama_pipe.py](./resume_assistant_ollama_pipe.py) 的設定，以及使用本機模型時的調整方式。安裝方式請看[履歷表單助手的步驟](./README.md#步驟)。

## 確認資料留在本機

程式預設的 `gpt-oss:20b-cloud` 在 Ollama 的雲端執行，只適合用虛構資料測試流程。處理真實履歷前，請完成下列步驟。

1. 執行 `ollama list`，選擇名稱結尾不是 `-cloud` 的模型。
2. 在設定項目把 `OLLAMA_MODEL` 改成該模型。
3. 確認 `OLLAMA_API_URL` 指向自己的主機。

> Raspberry Pi 適合執行較小的模型，但小型模型較容易漏填欄位或輸出錯誤格式，請務必人工核對。

## 設定

| 項目 | 內容 |
| --- | --- |
| `OLLAMA_API_URL` | 使用主機網路時為 `http://127.0.0.1:11434/v1/chat/completions` |
| `OLLAMA_MODEL` | 需與 `ollama list` 顯示的名稱相同 |
| 範本位置 | `/app/backend/data/uploads/template_form.docx` |

Open WebUI 未使用主機網路時，請參考[確認連線網址](../串接本機ollama_api.md#確認連線網址)。

## 讓模型輸出正確格式

資料齊全時，程式需要模型輸出 **JSON** 格式。本機模型常會在前後加上說明，例如「好的，以下是整理結果」。程式用三種方法處理。

1. **明確要求**：系統提示詞要求直接輸出 JSON，不要加前言。
2. **降低隨機性**：`temperature` 設為 `0.2`，讓輸出更穩定。
3. **擷取內容**：用 **正規表示式（Regular Expression）** 找出大括號中的資料。

```python
match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
```

`re.DOTALL` 讓搜尋可以跨越多行。找不到程式碼區塊時，程式會再嘗試尋找直接寫出的大括號。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 無法連線到 Ollama | 確認 Ollama 正在執行，並核對 `OLLAMA_API_URL` |
| 等待後顯示逾時 | 改用較小的模型 |
| 畫面出現 JSON，卻沒有下載 | 模型輸出的格式不完整，請輸入 `請重新輸出完整的 JSON` |

[⬅️ Gemini 版說明](./注意事項.md) ｜ [🏠 回總覽](../../README.md) ｜ [檔案存取與掛載 ➔](./檔案存取與掛載.md)
