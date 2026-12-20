[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 01 第一個自訂工具](./README.md) › 除錯與測試

# 除錯與測試：第一個自訂工具

工具沒有正常運作時，先單獨測試程式，再測試 MCP 連線，最後才檢查 Open WebUI。從最裡層開始，比較容易找到問題。

| 順序 | 測試方式 | 能確認什麼 |
| --- | --- | --- |
| 1 | [直接呼叫函式](#直接呼叫函式) | 計算或查詢邏輯正確 |
| 2 | [用 MCP 用戶端測試](#用-mcp-用戶端測試) | 工具已登記，MCP 溝通正常 |
| 3 | [用網頁測試](#用網頁測試) | mcpo 能轉換並提供工具 |
| 4 | [查看執行紀錄](#查看執行紀錄) | 工具收到的參數與執行過程 |

開始前，先依照 [uv 開發環境](./uv開發環境.md)安裝套件並啟用虛擬環境（Virtual Environment）。以下指令都在 `範例檔/mcpo-custom` 執行。

## 直接呼叫函式

```bash
python test_tools.py
```

**預期結果**：顯示 `8` 與 `Hello 小明, 這是自訂 MCP Server`。

## 用 MCP 用戶端測試

[`test_client.py`](./範例檔/mcpo-custom/test_client.py) 會啟動 `server.py`，並像 AI 軟體一樣透過 **模型上下文協定（MCP）** 呼叫工具。

```bash
python test_client.py
```

**預期結果**：

```text
工具列表: ['hello', 'add']
add(3, 5) 結果: 8
```

畫面可能夾雜 `Processing request` 訊息，屬於正常紀錄。

<details>
<summary>查看 <code>test_client.py</code> 的完整程式</summary>

```python
# test_client.py - 透過 MCP 協定測試 server.py
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("工具列表:", [tool.name for tool in tools.tools])

            # 測試其他工具時，修改工具名稱與參數
            result = await session.call_tool("add", arguments={"a": 3, "b": 5})
            print("add(3, 5) 結果:", result.content[0].text)


asyncio.run(main())
```

測試其他工具時，修改 `call_tool` 的工具名稱與 `arguments`。

</details>

## 用網頁測試

1. 啟動 mcpo。

```bash
mcpo --port 8000 -- python server.py
```

2. 在同一台電腦的瀏覽器開啟 `http://localhost:8000/docs`。
3. 展開 `/add`，點選 `Try it out`。
4. 將 `a` 改成 `3`，`b` 改成 `5`。
5. 點選 `Execute`。

**預期結果**：`Response body` 顯示 `8`。測試完成後，在終端機按 `Ctrl + C` 停止。

出現 `address already in use` 時，表示 8000 已被使用。改用 `--port 8010`，網址也要同步修改。

## 查看執行紀錄

用 `logging` 記下工具收到的參數。在 `server.py` 上方加入設定，再修改 `add`。

```python
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@mcp.tool()
def add(a: int, b: int) -> int:
    """將兩個整數相加。"""
    logger.info("add 收到 a=%s, b=%s", a, b)
    return a + b
```

重新啟動 mcpo 並執行工具，終端機會顯示 `add 收到 a=3, b=5`。部署到 Docker 後，改用 `docker compose logs -f mcpo-custom` 查看。

> 不要用 `print()` 除錯。標準輸出用來傳送 MCP 訊息，混入其他文字可能造成解析錯誤。紀錄中也不要寫入金鑰（Key）或客戶資料。

[⬅️ 回到第一個自訂工具](./README.md)
