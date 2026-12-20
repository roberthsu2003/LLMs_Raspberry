[🏠 課程總覽](../../README.md) › MCP 總覽

# 用 MCP 讓模型使用外部工具

同事問 AI「台北現在幾點？」或「上個月的訂單有幾筆？」，模型只能猜，因為它看不到時鐘，也連不到公司的資料。**模型上下文協定（Model Context Protocol, MCP）** 規定了模型與外部工具溝通的共同格式。工具照著這個格式製作一次，支援 MCP 的軟體都能使用。

![大型語言模型透過 MCP 用戶端連接 Figma、PostgreSQL 與自訂 MCP 伺服器，再由伺服器存取外部應用程式與企業內部系統](./images/mcp流程概念圖.jpg)

上圖以 Claude Desktop 為例。本單元改用 Open WebUI，原理相同。

## 兩種連線方式

![第一種方式由 mcpo 把 MCP 轉成 OpenAPI 再交給 Open WebUI，第二種方式由 Open WebUI 以 Streamable HTTP 直接連接 MCP 伺服器](./images/connection-types.svg)

| 方式 | 適合的工具 | Open WebUI 的連線類型 |
| --- | --- | --- |
| 經過 mcpo | 只支援標準輸入輸出（stdio）的 MCP 伺服器（Server） | `OpenAPI` |
| 直接連線 | 支援 `Streamable HTTP` 的 MCP 伺服器 | `MCP` |

本單元以 mcpo 為主。許多現成工具只支援 stdio，而且 Open WebUI 目前仍將直接連接 MCP 標示為實驗性功能。想了解如何選擇，請看[架構規劃](./MCP_Server_架構規劃.md)。

## 適用情境

- 讓模型取得時間、天氣等即時資料。
- 用自己的話查詢公司資料庫（Database），不必寫查詢語法。
- 將同一套工具提供給不同的 AI 軟體使用。

## 先備知識與環境需求

- 已用 Docker 安裝 Open WebUI，並能以管理員身分登入。
- 已在 Ollama 下載支援工具呼叫的模型。執行 `ollama show 模型名稱`，在 `Capabilities` 看到 `tools` 就表示支援。
- 能在終端機切換資料夾並執行指令。需要複習時，請看[指令操作說明](../../Linux指令操作說明/README.md)。
- 自訂工具的章節會用到 Python。不必先會寫，但要能跟著修改範例。

## 快速開始

從[讓模型查詢時間](./open-webui如何使用MCP.md)開始。完成後，模型會呼叫時間工具，回答正確的台北時間。

## 章節導覽

### 使用現成的工具

| 章節 | 完成後會看到 |
| --- | --- |
| [入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) | 模型使用時間工具回答台北時間 |
| [入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) | 用自己的映像檔啟動時間工具 |
| [入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) | 一個指令就能啟動工具 |
| [入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) | 從外部網路使用時間工具 |
| [入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md) | 一次提問就能取得時間與天氣 |

### 製作自己的工具

| 章節 | 完成後會看到 |
| --- | --- |
| [自訂 00 認識 FastMCP](./自訂MCP_00_認識FastMCP.md) | 看懂 Python 函式如何變成工具 |
| [自訂 01 第一個自訂工具](./自訂MCP_01_第一個自訂工具/README.md) | 模型用工具算出含稅金額 |
| [自訂 02 呼叫外部 API](./自訂MCP_02_呼叫外部API/README.md) | 模型查詢台灣各地的即時天氣 |
| [自訂 03 整合資料庫](./自訂MCP_03_整合資料庫/README.md) | 用一般問句查詢 PostgreSQL |
| [自訂 04 部署與維護](./自訂MCP_04_整合mcpo部署/README.md) | 工具能自動啟動並受金鑰保護 |
| [規劃 選擇 MCP 架構](./MCP_Server_架構規劃.md) | 選出適合的連線與部署方式 |

## 使用前注意

- **只安裝可信任的工具**。MCP 伺服器能執行程式，也可能讀取資料或連到外部網站。
- **不要公開 mcpo 的埠號（Port）**。範例沒有設定金鑰（Key），同一個網路內的人都能呼叫工具。設定方式請看[部署與維護](./自訂MCP_04_整合mcpo部署/README.md#加上-api-金鑰)。
- **模型可能沒有呼叫工具就直接回答**。請展開回答中的工具呼叫紀錄，確認資料來源。

[🏠 回課程總覽](../../README.md)
