[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › 自訂 01 第一個自訂工具

**學習進度** ｜ [自訂 00 認識 FastMCP](../自訂MCP_00_認識FastMCP.md) ｜ **自訂 01 第一個自訂工具** ｜ [自訂 02 呼叫外部 API](../自訂MCP_02_呼叫外部API/README.md) ｜ [自訂 03 整合資料庫](../自訂MCP_03_整合資料庫/README.md) ｜ [自訂 04 部署與維護](../自訂MCP_04_整合mcpo部署/README.md) ｜ [規劃 選擇 MCP 架構](../MCP_Server_架構規劃.md)

# 自訂 01 第一個自訂工具

**本章導覽** ｜ [認識範例檔](#認識範例檔) ｜ [在本機測試](#在本機測試) ｜ [讀懂程式](#讀懂程式) ｜ [在 Open WebUI 使用](#在-open-webui-使用) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

模型計算金額時偶爾會算錯。把計算交給程式，模型只負責理解問題與說明結果，答案就會穩定。本章先用兩個簡單工具熟悉做法，再改成計算含稅金額。

## 認識範例檔

| 檔案 | 用途 |
| --- | --- |
| [`server.py`](./範例檔/mcpo-custom/server.py) | 工具本身，主要修改這個檔案 |
| [`requirements.txt`](./範例檔/mcpo-custom/requirements.txt) | 需要安裝的 Python 套件 |
| [`test_tools.py`](./範例檔/mcpo-custom/test_tools.py) | 直接測試函式 |
| [`test_client.py`](./範例檔/mcpo-custom/test_client.py) | 透過 MCP 測試工具 |
| [`Dockerfile`](./範例檔/mcpo-custom/Dockerfile)、[`docker-compose.yml`](./範例檔/docker-compose.yml) | 部署到 Docker |

## 在本機測試

可在 Raspberry Pi 或自己的電腦操作。先依照 [uv 開發環境](./uv開發環境.md)安裝 uv。

1. 從專案根目錄進入程式資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_01_第一個自訂工具/範例檔/mcpo-custom
```

2. 建立虛擬環境（Virtual Environment）。

```bash
uv venv
```

3. 安裝套件。

```bash
uv pip install -r requirements.txt
```

4. 啟用虛擬環境。

```bash
source .venv/bin/activate
```

5. 測試工具。

```bash
python test_tools.py
```

**預期結果**：

```text
8
Hello 小明, 這是自訂 MCP Server
```

其他測試方式請看[除錯與測試](./Debug與測試.md)。

## 讀懂程式

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("Custom Tools")


@mcp.tool()
def hello(name: str) -> str:
    """向指定對象打招呼。"""
    return f"Hello {name}, 這是自訂 MCP Server"


@mcp.tool()
def add(a: int, b: int) -> int:
    """將兩個整數相加。"""
    return a + b


if __name__ == "__main__":
    mcp.run()
```

| 程式 | 用途 | 是否需要修改 |
| --- | --- | --- |
| `FastMCP("Custom Tools")` | 建立 **模型上下文協定（MCP）** 伺服器（Server），引號內是顯示名稱 | 可改名稱 |
| `@mcp.tool()` | 將下方函式登記為工具 | 直接沿用 |
| `name: str` | 參數名稱與型別。`str` 是文字，`int` 是整數 | 依需求修改 |
| `"""向指定對象打招呼。"""` | 告訴模型何時使用這個工具 | 務必寫清楚 |
| `return` | 傳回給模型的結果 | 依需求修改 |
| `mcp.run()` | 啟動伺服器 | 直接沿用 |

## 在 Open WebUI 使用

以下步驟在 Raspberry Pi 執行。Open WebUI 已經啟動，並加入 `webui-net` 網路。

1. 進入 `docker-compose.yml` 所在的資料夾。若仍在 `mcpo-custom`，執行 `cd ..`。
2. 只啟動自訂工具，不影響正在執行的 Open WebUI。

```bash
docker compose up -d --build mcpo-custom
```

3. 開啟 `http://<樹莓派IP>:8003/docs`，確認列出 `/hello` 與 `/add`。
4. 在 Open WebUI 的 **管理員控制台 → 設定 → 外掛功能** 新增連線。
5. 類型選擇 `OpenAPI`，網址依安裝方式填寫。

| Open WebUI 的安裝方式 | URL |
| --- | --- |
| 橋接網路（Bridge Network） | `http://mcpo-custom:8000` |
| 主機網路 | `http://127.0.0.1:8003` |

6. 開啟新對話並啟用工具，輸入 `請用工具計算 1280 加 3560。`

**預期結果**：工具呼叫紀錄顯示 `add`，回答為 `4840`。

設定檔的說明、更新方式與金鑰設定，請看[部署與維護](../自訂MCP_04_整合mcpo部署/README.md)。

## 自己改改看

在 `server.py` 的 `if __name__` 上方加入計算含稅金額的工具。

```python
@mcp.tool()
def add_tax(price: int, rate: float = 5) -> int:
    """計算含稅金額。price 是未稅金額，rate 是稅率百分比，未提供時使用 5。"""
    return round(price * (1 + rate / 100))
```

1. 在 `test_tools.py` 加入 `from server import add_tax` 與 `print(add_tax(1000))`。
2. 執行 `python test_tools.py`，確認多出一行 `1050`。
3. 重新執行 `docker compose up -d --build mcpo-custom`。
4. 在 Open WebUI 詢問 `未稅金額 12800 元，請用工具計算含稅金額。`

**預期結果**：回答為 `13440` 元。

完成後，再試著新增 `discount(price, percent)`，計算折扣後的金額。

[↑ 回到本章導覽](#自訂-01-第一個自訂工具)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `No module named 'mcp'` | 尚未啟用虛擬環境，執行 `source .venv/bin/activate` |
| `No module named 'mcp.server.fastmcp'` | 裝到 2.x 版。依 `requirements.txt` 重新安裝 |
| 新工具沒有出現在 `/docs` | 重新執行 `docker compose up -d --build mcpo-custom` |
| `/docs` 有新工具，對話中卻找不到 | 重新整理 Open WebUI 頁面，再開啟新對話 |

## 自我檢核

- `test_tools.py` 的結果與預期相同。
- 模型使用 `add_tax` 算出正確的含稅金額。

[⬅️ 自訂 00 認識 FastMCP](../自訂MCP_00_認識FastMCP.md) ｜ [🏠 回總覽](../README.md) ｜ [自訂 02 呼叫外部 API ➔](../自訂MCP_02_呼叫外部API/README.md)
