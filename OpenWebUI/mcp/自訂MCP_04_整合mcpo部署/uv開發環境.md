[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 04 部署與維護](./README.md) › uv 開發環境

# uv 開發環境：部署與維護

部署前，先在虛擬環境（Virtual Environment）確認程式可以執行。尚未安裝 uv 時，先完成[安裝步驟](../自訂MCP_01_第一個自訂工具/uv開發環境.md#安裝-uv)。

1. 從專案根目錄進入程式資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_04_整合mcpo部署/範例檔/mcpo-custom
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

5. 執行測試。

```bash
python test_tools.py
```

**預期結果**：顯示 `8` 與 `Hello 小明, 這是自訂 MCP Server`。

確認成功後，再依照[部署與維護](./README.md#啟動並驗收)啟動 Docker 服務。

[⬅️ 回到部署與維護](./README.md)
