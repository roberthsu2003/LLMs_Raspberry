[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 03 整合資料庫](./README.md) › uv 開發環境

# uv 開發環境：整合資料庫

一般情況建議直接[在 Docker 內測試](./Debug與測試.md#檢查查詢程式)。需要頻繁修改查詢程式時，再於 Raspberry Pi 建立虛擬環境（Virtual Environment）。尚未安裝 uv 時，先完成[安裝步驟](../自訂MCP_01_第一個自訂工具/uv開發環境.md#安裝-uv)。

1. 在 `範例檔` 資料夾啟動資料庫（Database）。

```bash
docker compose up -d postgres
```

2. 進入程式資料夾。

```bash
cd mcpo-custom
```

3. 建立虛擬環境。

```bash
uv venv
```

4. 安裝套件。

```bash
uv pip install -r requirements.txt
```

5. 啟用虛擬環境。

```bash
source .venv/bin/activate
```

6. 設定連線網址，將 `你的密碼` 換成 `.env` 內的密碼。

```bash
export DATABASE_URI="postgresql://pi:你的密碼@localhost:5432/mydb"
```

7. 執行測試。

```bash
python test_tools.py
```

**預期結果**：最後顯示 `✓ 所有測試通過`。關閉終端機後，連線網址的設定就會消失，下次要重新執行第 5、6 步。

[⬅️ 回到整合資料庫](./README.md)
