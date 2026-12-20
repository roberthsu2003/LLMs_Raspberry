[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › 自訂 03 整合資料庫

**學習進度** ｜ [自訂 00 認識 FastMCP](../自訂MCP_00_認識FastMCP.md) ｜ [自訂 01 第一個自訂工具](../自訂MCP_01_第一個自訂工具/README.md) ｜ [自訂 02 呼叫外部 API](../自訂MCP_02_呼叫外部API/README.md) ｜ **自訂 03 整合資料庫** ｜ [自訂 04 部署與維護](../自訂MCP_04_整合mcpo部署/README.md) ｜ [規劃 選擇 MCP 架構](../MCP_Server_架構規劃.md)

# 自訂 03 整合資料庫

**本章導覽** ｜ [認識範例檔](#認識範例檔) ｜ [啟動資料庫並測試](#啟動資料庫並測試) ｜ [在 Open WebUI 使用](#在-open-webui-使用) ｜ [讀懂程式](#讀懂程式) ｜ [自己改改看](#自己改改看) ｜ [保存與重建資料](#保存與重建資料) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

主管想知道「台灣最近三天的數字」，同事卻得先學會查詢語法。本章讓模型透過工具讀取 **資料庫（Database）**，用一般問句就能取得資料。

![使用者提問後，模型選擇查詢工具，工具以唯讀方式查詢 PostgreSQL，再由模型整理成回答](../images/database-tool.svg)

模型只能使用你寫好的查詢，不能自行執行資料庫指令。程式也將連線設為唯讀，避免資料被修改。

> 範例使用 COVID-19 資料表的格式，但附上的數字 **全部是虛構資料**，只供練習，不可引用。

## 認識範例檔

| 檔案 | 用途 |
| --- | --- |
| [`docker-compose.yml`](./範例檔/docker-compose.yml) | 啟動 PostgreSQL 資料庫與查詢工具 |
| [`postgres-init/01_world.sql`](./範例檔/postgres-init/01_world.sql) | 建立 `world` 資料表與練習資料 |
| [`mcpo-custom/server.py`](./範例檔/mcpo-custom/server.py) | 五個查詢工具 |
| [`mcpo-custom/test_tools.py`](./範例檔/mcpo-custom/test_tools.py) | 逐一測試工具 |

`world` 資料表有五個欄位：`國家`、`日期`、`總確診數`、`總死亡數`、`解除隔離數`。

| 工具 | 用途 |
| --- | --- |
| `get_covid_by_country` | 查詢指定國家的資料，由新到舊排列 |
| `get_covid_by_date` | 查詢指定日期，最多列出 20 國 |
| `get_top_countries` | 依確診數或死亡數排名 |
| `get_covid_summary` | 查看資料筆數與日期範圍 |
| `list_table_columns` | 列出資料表欄位，供除錯使用 |

## 啟動資料庫並測試

1. 在 Raspberry Pi 從專案根目錄進入範例資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_03_整合資料庫/範例檔
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 用 `nano .env` 修改 `POSTGRES_PASSWORD`。密碼只使用英文字母與數字，其他符號可能讓連線網址失效。
4. 啟動資料庫。

```bash
docker compose up -d postgres
```

5. 執行測試。

```bash
docker compose run --rm --build postgres-mcp python test_tools.py
```

**預期結果**：最後一行顯示 `✓ 所有測試通過`。台灣最新一筆資料為 `2024-01-15`，確診數為 `1200`。

## 在 Open WebUI 使用

1. 啟動查詢工具。

```bash
docker compose up -d --build postgres-mcp
```

2. 開啟 `http://<樹莓派IP>:8002/docs`，確認列出五個工具。
3. 在 Open WebUI 的 **管理員控制台 → 設定 → 外掛功能** 新增類型為 `OpenAPI` 的連線。橋接網路（Bridge Network）填入 `http://postgres-mcp:8000`，主機網路填入 `http://127.0.0.1:8002`。
4. 開啟新對話並啟用工具，輸入 `請用工具查詢台灣最近三筆資料，整理成表格。`

**預期結果**：工具呼叫紀錄顯示 `get_covid_by_country`，表格包含 1 月 13 日至 15 日的資料。

## 讀懂程式

**欄位名稱集中在 `SCHEMA`**。改用其他資料表時，先修改這裡。

```python
SCHEMA = {
    "table": "world",
    "country": "國家",
    "date": "日期",
    "confirmed": "總確診數",
    "deaths": "總死亡數",
    "recovered": "解除隔離數",
}
```

**連線設為唯讀**。連線資料來自環境變數 `DATABASE_URI`，由 Docker Compose 傳入。

```python
conn = psycopg2.connect(uri, connect_timeout=5)
conn.set_session(readonly=True)  # 只允許查詢，避免資料被修改
```

**使用者輸入與查詢語法分開**。模型填入的文字交給 `%s`，由資料庫套件安全處理。

```python
cur.execute(
    'SELECT "日期", "總確診數" FROM "world" WHERE "國家" ILIKE %s LIMIT %s',
    (f"%{country_name}%", _limit(limit)),
)
```

> 不要用 f-string 把使用者輸入直接放進查詢語法，否則有人可能藉由特殊文字讀取其他資料。欄位與資料表名稱只能使用程式內固定的 `SCHEMA`。

中文欄位名稱要加上雙引號，程式中的 `_q()` 會處理。`_limit()` 則將筆數限制在 1 到 100，避免一次取出過多資料。

## 自己改改看

新增工具，計算某國在資料期間增加的確診數。

1. 在 `server.py` 的 `if __name__` 上方加入程式。

```python
@mcp.tool()
def get_covid_growth(country_name: str) -> str:
    """計算指定國家在資料期間增加的確診數。參數 country_name 例如 台灣、日本。"""
    sql = 'SELECT MAX("總確診數") - MIN("總確診數") AS diff FROM "world" WHERE "國家" = %s'
    try:
        with get_cursor() as cur:
            cur.execute(sql, (country_name,))
            diff = cur.fetchone()["diff"]
    except Exception as e:
        return f"查詢失敗: {e}"
    return f"{country_name}增加 {diff} 例" if diff is not None else f"找不到「{country_name}」的資料"
```

2. 重新執行 `docker compose up -d --build postgres-mcp`。
3. 在 `/docs` 測試 `get_covid_growth`，`country_name` 填入 `台灣`。

**預期結果**：顯示 `台灣增加 200 例`。

## 保存與重建資料

資料保存在 Docker Volume `my-postgres-data`，刪除容器（Container）後仍會保留。

| 想做的事 | 指令 |
| --- | --- |
| 查看 Volume | `docker volume inspect my-postgres-data` |
| 備份資料庫 | `docker compose exec -T postgres pg_dump -U pi mydb > backup.sql` |
| 進入資料庫 | `docker compose exec postgres psql -U pi mydb` |

`postgres-init` 只在資料庫第一次啟動時執行。修改其中的 SQL 或 `.env` 的密碼後，已建立的資料庫不會跟著改變。

<details>
<summary>刪除練習資料並重新建立</summary>

> 下列指令會 **永久刪除** `my-postgres-data` 內的所有資料。放有自己的資料時，請先備份。

```bash
docker compose down
docker volume rm my-postgres-data
docker compose up -d postgres
```

</details>

<details>
<summary>PostgreSQL 版本與資料位置</summary>

範例固定使用 `postgres:17`，資料位置為 `/var/lib/postgresql/data`。PostgreSQL 18 起，官方映像檔（Image）改用 `/var/lib/postgresql`，直接更換版本會無法啟動或讀不到資料。

原有資料若由其他主要版本建立，請將映像檔標籤改成相同版本。升級前先用 `pg_dump` 備份，再匯入新版資料庫。

</details>

[↑ 回到本章導覽](#自訂-03-整合資料庫)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `password authentication failed` | 密碼在第一次啟動後才修改。改回原本的密碼，或刪除練習資料後重建 |
| `relation "world" does not exist` | Volume 已有舊資料，所以沒有執行初始化。匯入 `01_world.sql` 或重建練習資料 |
| `column ... does not exist` | 執行 `list_table_columns`，依實際欄位修改 `SCHEMA` |
| `postgres-mcp` 一直沒有啟動 | 執行 `docker compose ps`，確認 `postgres` 的狀態為 `healthy` |

更多檢查方式請看[除錯與測試](./Debug與測試.md)。

## 自我檢核

- 測試程式顯示 `✓ 所有測試通過`。
- 模型整理的數字與工具呼叫紀錄相同。
- 能說明唯讀連線與 `%s` 分別避免什麼問題。

[⬅️ 自訂 02 呼叫外部 API](../自訂MCP_02_呼叫外部API/README.md) ｜ [🏠 回總覽](../README.md) ｜ [自訂 04 部署與維護 ➔](../自訂MCP_04_整合mcpo部署/README.md)
