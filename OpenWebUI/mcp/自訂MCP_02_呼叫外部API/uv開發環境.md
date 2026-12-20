[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 02 呼叫外部 API](./README.md) › uv 開發環境

# uv 開發環境：呼叫外部 API

天氣範例需要 `requests` 套件，請使用獨立的虛擬環境（Virtual Environment）。尚未安裝 uv 時，先完成[安裝步驟](../自訂MCP_01_第一個自訂工具/uv開發環境.md#安裝-uv)。

1. 從專案根目錄進入程式資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_02_呼叫外部API/範例檔/mcpo-custom
```

2. 建立虛擬環境。

```bash
uv venv
```

3. 安裝套件。

```bash
uv pip install -r requirements.txt
```

4. 啟用虛擬環境。Windows PowerShell 改用 `.venv\Scripts\Activate.ps1`。

```bash
source .venv/bin/activate
```

5. 查詢即時天氣。

```bash
python test_tools.py
```

**預期結果**：顯示台北與高雄的氣溫。

[⬅️ 回到呼叫外部 API](./README.md)
