[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 自訂 00 認識 FastMCP

**學習進度** ｜ **自訂 00 認識 FastMCP** ｜ [自訂 01 第一個自訂工具](./自訂MCP_01_第一個自訂工具/README.md) ｜ [自訂 02 呼叫外部 API](./自訂MCP_02_呼叫外部API/README.md) ｜ [自訂 03 整合資料庫](./自訂MCP_03_整合資料庫/README.md) ｜ [自訂 04 部署與維護](./自訂MCP_04_整合mcpo部署/README.md) ｜ [規劃 選擇 MCP 架構](./MCP_Server_架構規劃.md)

# 自訂 00 認識 FastMCP

**本章導覽** ｜ [從一個函式開始](#從一個函式開始) ｜ [FastMCP 處理了哪些工作](#fastmcp-處理了哪些工作) ｜ [兩種傳輸方式](#兩種傳輸方式) ｜ [MCP 與其他擴充方式](#mcp-與其他擴充方式) ｜ [自我檢核](#自我檢核)

現成工具不會知道公司的報價規則，也連不到內部資料。**FastMCP** 讓你用幾行 Python，把自己的函式變成模型可以使用的工具。

## 從一個函式開始

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Demo Server")


@mcp.tool()
def add(a: int, b: int) -> int:
    """將兩個整數相加。"""
    return a + b


if __name__ == "__main__":
    mcp.run()
```

模型看不到程式內容，只會收到工具的說明。FastMCP 依下表自動產生。

| 程式中的內容 | 模型得到的資訊 |
| --- | --- |
| 函式名稱 `add` | 工具名稱 |
| `"""將兩個整數相加。"""` | 工具用途，模型依此判斷何時使用 |
| `a: int, b: int` | 需要兩個整數參數 |

因此，說明文字要寫清楚用途與參數格式。寫得太模糊，模型就可能選錯工具。

## FastMCP 處理了哪些工作

**模型上下文協定（Model Context Protocol, MCP）** 是由 Anthropic 提出的開放標準，規定用戶端（Client）與伺服器（Server）如何交換訊息。

1. 用戶端與伺服器互相確認版本與功能。
2. 用戶端取得工具清單。
3. 模型選擇工具並填入參數。
4. 伺服器執行工具，傳回結果。

FastMCP 會處理訊息格式、參數檢查與錯誤回報，你只需要撰寫工具本身。

## 兩種傳輸方式

| 傳輸方式 | 如何溝通 | 適合情境 |
| --- | --- | --- |
| 標準輸入輸出（stdio） | 用戶端啟動程式，透過文字輸入與輸出交換訊息 | 同一台電腦上的工具，本單元的主要做法 |
| `Streamable HTTP` | 透過網址連線，需要時可持續傳回進度 | 多人共用或獨立部署的工具 |

MCP 的訊息採用 JSON-RPC 格式。標準傳輸方式是上述兩種，**不需要 WebSocket**。

`mcp.run()` 預設（Default）使用 stdio。直接執行 `python server.py` 後畫面沒有反應是正常的，程式正在等待用戶端傳來訊息。按 `Ctrl + C` 可以結束。

> 使用 stdio 時，**不要在工具中使用 `print()`**。印出的文字會混進 MCP 訊息，可能造成解析錯誤。需要記錄時，請使用[除錯教學](./自訂MCP_01_第一個自訂工具/Debug與測試.md#查看執行紀錄)介紹的 `logging`。

## MCP 與其他擴充方式

| 比較 | MCP | Open WebUI Functions |
| --- | --- | --- |
| 誰決定執行 | 模型判斷是否需要 | 依程式的固定流程、事件或按鈕執行 |
| 執行位置 | 獨立的程式 | Open WebUI 內部 |
| 其他 AI 軟體能否使用 | 支援 MCP 即可 | 只能在 Open WebUI 內執行 |
| 適合 | 查詢資料、操作外部系統 | 調整訊息、加入按鈕、固定的多步驟流程 |

<details>
<summary>套件版本：FastMCP、MCPServer 與 <code>mcp&lt;2</code></summary>

- 本單元使用官方 `mcp` 套件 1.x 內的 FastMCP，匯入方式為 `from mcp.server.fastmcp import FastMCP`。
- `mcp` 2.x 將 FastMCP 改名為 `MCPServer`，上述匯入方式會出現 `ModuleNotFoundError`。mcpo 0.0.23 也需要 1.x，因此範例的 `requirements.txt` 都寫成 `mcp<2`。
- 另有一個獨立維護的 `fastmcp` 套件，功能較多，匯入方式為 `from fastmcp import FastMCP`。查詢網路文章時，請先確認使用哪一個套件。

</details>

## 自我檢核

- 能說明模型依據哪些資訊選擇工具。
- 能說明 stdio 與 `Streamable HTTP` 的差別。
- 能解釋為什麼工具中不適合使用 `print()`。

[⬅️ 入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md) ｜ [🏠 回總覽](./README.md) ｜ [自訂 01 第一個自訂工具 ➔](./自訂MCP_01_第一個自訂工具/README.md)
