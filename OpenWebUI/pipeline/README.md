[🏠 課程總覽](../../README.md) › 流程設計總覽

# 把多個步驟串成固定流程

整理會議紀錄時，通常要先找出待辦事項，再檢查負責人與期限，最後做成表格。只靠一段提示詞，模型每次的做法可能不同。把步驟寫成 **流程（Pipeline）**，程式就會依固定順序執行，模型只負責需要理解文字的部分。

> **重要更新**：官方已停止維護獨立的 **Pipeline Server（Pipelines）**，不再修補錯誤與安全性問題，並要求新舊環境都不要使用。請看[官方公告](https://github.com/open-webui/pipelines)。
>
> 本單元改用 Open WebUI 內建的 **自訂模型（Pipe）函式** 完成相同工作。不必另外啟動伺服器（Server），學過的流程觀念仍然適用。

![舊做法由 Open WebUI 連到獨立的 Pipeline Server，新做法直接在 Open WebUI 內執行 Pipe 函式](./images/replace-server.svg)

## 選擇你的起點

| 你的情況 | 從這裡開始 |
| --- | --- |
| 第一次學習流程設計 | [00 認識流程與相容介面](./Pipeline_00_認識Pipeline/README.md)，再完成第 01、03、04 章 |
| 正在使用 Pipeline Server | [02 停用舊服務並保留對外連線](./Pipeline_02_整合Cloudflare/README.md) |
| 手上有舊的 Pipeline 程式 | [05 舊程式對照與常見問題](./Pipeline_完整教學指南.md) |

## 先備知識與環境需求

- 已完成 [Functions 單元](../Functions/README.md)的第 01 至 03 章，會新增函式並修改設定項目。
- 能以管理員身分登入 Open WebUI。
- 第 01 章需要 Ollama 與一個已下載的模型。
- 第 04 章需要能執行 Python 的終端機。

## 章節導覽

| 章節 | 完成後會看到 |
| --- | --- |
| [00 認識流程與相容介面](./Pipeline_00_認識Pipeline/README.md) | 看懂提問與回答的資料格式 |
| [01 第一個多步驟流程](./Pipeline_01_第一個Pipeline/README.md) | 會議紀錄自動整理成待辦表格 |
| [02 停用舊服務並保留對外連線](./Pipeline_02_整合Cloudflare/README.md) | 移除 Pipeline Server，原有對話與公開網址仍可使用 |
| [03 改寫維基百科流程](./Pipeline_03_程式碼實作/README.md) | 一次查詢多個主題並附上來源 |
| [04 測試與除錯](./Pipeline_測試與Debug.md) | 在安裝前自動檢查五種情況 |
| [05 舊程式對照與常見問題](./Pipeline_完整教學指南.md) | 將舊程式改寫成 Pipe 或 Filter |

## 哪些工作適合寫成流程

| 需求 | 建議做法 |
| --- | --- |
| 步驟與順序固定，例如「找出、檢查、製作表格」 | 自訂模型（Pipe） |
| 只想修改提問或回答 | [過濾器（Filter）](../Functions/04_過濾器Filter.md) |
| 在回答下方加入按鈕 | [動作按鈕（Action）](../Functions/05_動作按鈕Action.md) |
| 由模型決定何時查詢資料 | [MCP 工具](../mcp/README.md) |
| 工作量大，需要在另一台電腦執行 | 另外建立服務，再由 Pipe 或 MCP 呼叫 |

[🏠 回課程總覽](../../README.md)
