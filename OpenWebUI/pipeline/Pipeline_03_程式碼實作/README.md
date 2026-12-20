[課程總覽](../../../README.md) › [流程設計總覽](../README.md) › 03 改寫維基百科流程

**學習進度** ｜ [00 認識流程與相容介面](../Pipeline_00_認識Pipeline/README.md) ｜ [01 第一個多步驟流程](../Pipeline_01_第一個Pipeline/README.md) ｜ [02 停用舊服務並保留對外連線](../Pipeline_02_整合Cloudflare/README.md) ｜ **03 改寫維基百科流程** ｜ [04 測試與除錯](../Pipeline_測試與Debug.md) ｜ [05 舊程式對照與常見問題](../Pipeline_完整教學指南.md)

# 03 改寫維基百科流程

**本章導覽** ｜ [安裝並使用](#安裝並使用) ｜ [讀懂程式](#讀懂程式) ｜ [新舊寫法對照](#新舊寫法對照) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

客服與業務常需要快速查詢陌生名詞，並附上資料來源。本章把舊的維基百科 Pipeline 改寫成自訂模型（Pipe）。它直接顯示查到的內容，**完全不使用語言模型**，因此不會自行編造摘要。

![程式分開多個主題，逐一查詢維基百科，再整理摘要與來源連結](../images/wikipedia-flow.svg)

## 安裝並使用

1. 開啟 [`wikipedia_pipe_zh.py`](./範例檔/wikipedia_pipe_zh.py)，複製全部內容。
2. 在 Open WebUI 開啟 **管理員控制台 → 函式**，新增函式。
3. 名稱填入 `中文維基百科查詢`，貼上程式碼並儲存。
4. 啟用函式。
5. 開啟新對話，在模型選單選擇 `中文維基百科查詢`。
6. 輸入 `樹莓派；Python`。

**預期結果**：畫面顯示兩個主題的摘要，各自附上「閱讀完整條目」與相關條目的連結。

> 維基百科的內容由志工編輯，可能有錯誤。重要資料請開啟原文，並查證其他來源。

### 調整設定項目

點選函式的齒輪圖示，可以修改下列設定項目（Valves）。

| 設定項目 | 預設值 | 用途 |
| --- | --- | --- |
| `API_URL` | `https://zh.wikipedia.org/w/api.php` | 查詢網址，通常不需修改 |
| `SUMMARY_LENGTH` | `300` | 摘要最多顯示幾個字 |
| `MAX_TOPICS` | `3` | 一次最多查詢幾個主題 |
| `TIMEOUT` | `15` | 每個主題最多等待幾秒 |

## 讀懂程式

| 部分 | 用途 |
| --- | --- |
| `_search` | 呼叫維基百科的 **應用程式介面（API）**，取得最相關的四個條目 |
| `_format` | 縮短摘要，加入來源與相關連結 |
| `pipe` | 分開主題、顯示進度並處理錯誤 |

**分開多個主題**。半形與全形分號都能使用。

```python
topics = [topic.strip() for topic in re.split("[;；]", content) if topic.strip()]
topics = topics[: self.valves.MAX_TOPICS]
```

**等待網路回應**。`httpx.AsyncClient` 搭配 `await`，等待時不會影響其他人的對話。

```python
async with httpx.AsyncClient(timeout=self.valves.TIMEOUT, headers=headers) as client:
    response = await client.get(self.valves.API_URL, params=params)
    response.raise_for_status()
```

**單一主題失敗時繼續處理**。程式會在該主題顯示錯誤，其他主題仍可正常查詢。

## 新舊寫法對照

[`wikipedia_pipeline_zh.py`](./範例檔/wikipedia_pipeline_zh.py) 是舊版程式，保留下來供你比較。

| 項目 | 舊版 Pipeline | 新版 Pipe |
| --- | --- | --- |
| 類別名稱 | `class Pipeline` | `class Pipe` |
| 取得提問 | 參數 `user_message` | `body["messages"][-1]["content"]` |
| 模型名稱 | 程式中的 `self.name` | 新增函式時填寫的名稱 |
| 系統產生標題 | 比對英文提示詞 | 檢查 `__task__` |
| 顯示進度 | 沒有 | `__event_emitter__` |
| 等待網路 | 同步等待 | `async` 與 `await` |
| 安裝位置 | 獨立伺服器（Server） | Open WebUI |

改寫時也修正了舊版的三個問題。

- 非串流模式只會得到空白回答。
- 中文條目的相關連結會變成底線，無法開啟。
- 比對標題要求時，將小寫文字與含大寫的 `Create a concise` 比較，永遠不會成立。

## 自己改改看

在摘要後方加入查詢日期，方便放進報告。

1. 在程式上方加入 `from datetime import date`。
2. 在 `_format` 最後的 `return text` 上方加入下列程式。

```python
text += f"\n\n查詢日期：{date.today().isoformat()}"
```

3. 儲存函式並開啟新對話，再查詢一次 `樹莓派`。

**預期結果**：摘要下方顯示今天的日期。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `查詢失敗（ConnectError）` | 確認 Raspberry Pi 能連上網際網路 |
| `查詢失敗（HTTPStatusError）` | 查詢過於頻繁或服務暫時無法使用，稍後再試 |
| 查到不相關的條目 | 使用更完整的名稱，例如將 `樹莓` 改成 `樹莓派` |
| 只出現三個主題 | 調高 `MAX_TOPICS` |

想在電腦上快速測試修改結果，請看[測試與除錯](../Pipeline_測試與Debug.md)。

## 自我檢核

- 一次能查詢兩個主題，且連結都能開啟。
- 能指出舊版 `user_message` 在新版中的對應寫法。
- 能說明為什麼這個 Pipe 不需要語言模型。

[⬅️ 02 停用舊服務並保留對外連線](../Pipeline_02_整合Cloudflare/README.md) ｜ [🏠 回總覽](../README.md) ｜ [04 測試與除錯 ➔](../Pipeline_測試與Debug.md)
