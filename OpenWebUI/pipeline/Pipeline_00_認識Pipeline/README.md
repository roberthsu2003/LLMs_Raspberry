[課程總覽](../../../README.md) › [流程設計總覽](../README.md) › 00 認識流程與相容介面

**學習進度** ｜ **00 認識流程與相容介面** ｜ [01 第一個多步驟流程](../Pipeline_01_第一個Pipeline/README.md) ｜ [02 停用舊服務並保留對外連線](../Pipeline_02_整合Cloudflare/README.md) ｜ [03 改寫維基百科流程](../Pipeline_03_程式碼實作/README.md) ｜ [04 測試與除錯](../Pipeline_測試與Debug.md) ｜ [05 舊程式對照與常見問題](../Pipeline_完整教學指南.md)

# 00 認識流程與相容介面

**本章導覽** ｜ [流程與一般提問的差別](#流程與一般提問的差別) ｜ [流程放在哪裡執行](#流程放在哪裡執行) ｜ [什麼是 OpenAI 相容介面](#什麼是-openai-相容介面) ｜ [自己試試看](#自己試試看) ｜ [自我檢核](#自我檢核)

請同事整理報表時，我們會說明先做什麼、再做什麼，以及完成後要檢查哪些欄位。**流程（Pipeline）** 就是把這份工作說明寫成程式，讓每次都依相同順序執行。

## 流程與一般提問的差別

以整理會議待辦為例。

| 比較 | 直接請模型整理 | 寫成流程 |
| --- | --- | --- |
| 執行順序 | 由模型決定 | 由程式固定 |
| 缺少負責人 | 模型可能自行猜測 | 程式標示「待確認」 |
| 輸出格式 | 每次可能不同 | 固定使用相同表格 |
| 發生錯誤 | 不容易知道原因 | 能看出停在哪一步 |

模型擅長理解文字，程式擅長計算、檢查與排序。設計流程時，把工作交給適合的一方。

## 流程放在哪裡執行

過去的做法是另外啟動 **Pipeline Server**。官方現在已停止維護，改為建議使用 Open WebUI 內建的函式（Function）。

| 舊的做法 | 現在的做法 |
| --- | --- |
| 自訂模型或流程 | [自訂模型（Pipe）](../../Functions/06_自訂模型Pipe.md) |
| 修改提問或回答的過濾器 | [過濾器（Filter）](../../Functions/04_過濾器Filter.md) |
| 連接 OpenAI 或其他模型服務 | 在 Open WebUI 直接新增連線 |
| 提供工具給模型使用 | [MCP](../../mcp/README.md) 或 Open WebUI 的工具 |
| 讓其他程式使用流程 | 透過 Open WebUI 的 **應用程式介面（API）** 呼叫 Pipe |

## 什麼是 OpenAI 相容介面

設定 AI 軟體時，常會看到「OpenAI 相容（OpenAI-compatible）」。意思是服務採用與 OpenAI 相同的 **溝通格式**，不代表一定使用 OpenAI 的模型，也不一定要付費。

它就像 USB-C 接頭。充電器與手機由不同公司製造，只要接頭規格相同就能使用。

![Open WebUI 用相同格式傳送提問，後方可以是 Ollama、雲端服務或自己建立的服務](../images/openai-compatible.svg)

相容的服務需要符合三項條件。

| 條件 | 內容 |
| --- | --- |
| 網址路徑 | `GET /v1/models` 查詢模型，`POST /v1/chat/completions` 進行對話 |
| 傳送的資料 | `model` 是模型名稱，`messages` 是對話內容 |
| 傳回的資料 | 回答放在 `choices[0].message.content` |

提問會整理成下列資料。

```json
{
  "model": "gemma3:4b",
  "messages": [
    {"role": "user", "content": "你好"}
  ]
}
```

服務傳回的資料如下。

```json
{
  "choices": [
    {"message": {"role": "assistant", "content": "你好！"}}
  ]
}
```

`role` 表示說話的人。`user` 是使用者，`assistant` 是模型，`system` 則是事先給模型的規則。Pipe 收到的 `body` 也使用相同結構，因此看懂這份資料後，就能讀懂下一章的程式。

## 自己試試看

在 Raspberry Pi 的終端機執行下列指令，將 `gemma3:4b` 換成 `ollama list` 顯示的模型名稱。

```bash
curl http://127.0.0.1:11434/v1/chat/completions \
  -H "Content-Type: application/json" \
  -d '{"model": "gemma3:4b", "messages": [{"role": "user", "content": "用一句話介紹台灣"}]}'
```

**預期結果**：在傳回資料的 `choices` 裡找到 `content`，內容就是模型的回答。

## 自我檢核

- 能說出一項適合交給模型、一項適合交給程式的工作。
- 能解釋「OpenAI 相容」為什麼不等於「使用 OpenAI 的模型」。
- 能在傳回的 JSON 中找到模型的回答。

[🏠 回總覽](../README.md) ｜ [01 第一個多步驟流程 ➔](../Pipeline_01_第一個Pipeline/README.md)
