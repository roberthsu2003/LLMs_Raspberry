[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › [自訂 03 整合資料庫](./README.md) › 除錯與測試

# 除錯與測試：整合資料庫

資料庫（Database）工具無法使用時，依序檢查資料庫、查詢程式與 Open WebUI 連線。以下 Docker 指令都在 `範例檔` 資料夾執行。

## 檢查資料庫

1. 查看服務狀態。

```bash
docker compose ps postgres
```

2. 確認狀態包含 `healthy`。
3. 查詢資料筆數。

```bash
docker compose exec postgres psql -U pi mydb -c 'SELECT COUNT(*) FROM "world"'
```

**預期結果**：使用附上的練習資料時，筆數為 `9`。

## 檢查查詢程式

測試所有工具。

```bash
docker compose run --rm --build postgres-mcp python test_tools.py
```

只查看資料表欄位。

```bash
docker compose run --rm postgres-mcp python test_tools.py --schema-only
```

**預期結果**：第一個指令顯示 `✓ 所有測試通過`，第二個指令列出五個欄位。欄位不同時，依結果修改 `server.py` 的 `SCHEMA`。

## 用網頁測試

1. 啟動服務。

```bash
docker compose up -d --build postgres-mcp
```

2. 開啟 `http://<樹莓派IP>:8002/docs`。
3. 展開 `/get_covid_by_country`，點選 `Try it out`。
4. 將 `country_name` 改成 `台灣`，再點選 `Execute`。

**預期結果**：顯示台灣的三筆資料。

<details>
<summary>不重建容器，直接在 Raspberry Pi 執行程式</summary>

1. 依照 [uv 開發環境](./uv開發環境.md)啟用虛擬環境（Virtual Environment）。
2. 在 `範例檔/mcpo-custom` 設定連線網址，將 `你的密碼` 換成 `.env` 內的密碼。

```bash
export DATABASE_URI="postgresql://pi:你的密碼@localhost:5432/mydb"
```

3. 執行 `python test_tools.py`，或用 `mcpo --port 8010 -- python server.py` 啟動網頁測試。

範例只允許 Raspberry Pi 本機連線到資料庫，從其他電腦無法直接連到 5432。

</details>

## 判斷問題來源

| 訊息 | 處理方式 |
| --- | --- |
| `Connection refused` | 執行 `docker compose up -d postgres` |
| `could not translate host name "postgres"` | `postgres` 只能在 Docker 網路內使用。直接執行程式時，主機名稱改成 `localhost` |
| `relation "world" does not exist` | 資料表尚未建立，請看[常見問題](./README.md#常見問題) |
| `cannot execute ... in a read-only transaction` | 工具嘗試修改資料。範例只允許查詢，這是正常的保護 |

[⬅️ 回到整合資料庫](./README.md)
