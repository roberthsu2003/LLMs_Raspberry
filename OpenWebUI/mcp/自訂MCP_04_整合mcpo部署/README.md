[課程總覽](../../../README.md) › [MCP 總覽](../README.md) › 自訂 04 部署與維護

**學習進度** ｜ [自訂 00 認識 FastMCP](../自訂MCP_00_認識FastMCP.md) ｜ [自訂 01 第一個自訂工具](../自訂MCP_01_第一個自訂工具/README.md) ｜ [自訂 02 呼叫外部 API](../自訂MCP_02_呼叫外部API/README.md) ｜ [自訂 03 整合資料庫](../自訂MCP_03_整合資料庫/README.md) ｜ **自訂 04 部署與維護** ｜ [規劃 選擇 MCP 架構](../MCP_Server_架構規劃.md)

# 自訂 04 部署與維護

**本章導覽** ｜ [認識部署設定](#認識部署設定) ｜ [啟動並驗收](#啟動並驗收) ｜ [更新工具](#更新工具) ｜ [加上 API 金鑰](#加上-api-金鑰) ｜ [不經過 mcpo 直接連線](#不經過-mcpo-直接連線) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

工具寫好後，還要能在重新開機後自動啟動、方便更新，並避免不相關的人使用。本章以 `hello` 與 `add` 為例，說明部署設定與日常維護。前兩章的工具也適用相同做法。

## 認識部署設定

| 檔案 | 用途 |
| --- | --- |
| [`docker-compose.yml`](./範例檔/docker-compose.yml) | 設定服務、網路與啟動指令 |
| [`mcpo-custom/Dockerfile`](./範例檔/mcpo-custom/Dockerfile) | 安裝套件並複製程式 |
| [`mcpo-custom/requirements.txt`](./範例檔/mcpo-custom/requirements.txt) | 套件清單 |
| [`mcpo-custom/server.py`](./範例檔/mcpo-custom/server.py) | 工具本身 |

自訂工具的服務設定如下。

```yaml
  mcpo-custom:
    build: ./mcpo-custom
    image: mcpo-custom
    container_name: mcpo-custom
    restart: always
    networks:
      - webui-net
    ports:
      - "8003:8000" # 左邊是 Raspberry Pi 的埠號，右邊是容器內的埠號
    command: >
      mcpo --port 8000 --
      python server.py
```

- `command` 中的 `--` 前面是 mcpo 的設定，後面是啟動工具的指令。
- `>` 會把下方幾行合併成一行，方便閱讀較長的指令。
- `networks` 讓 Open WebUI 能用 `mcpo-custom` 這個名稱連線。

## 啟動並驗收

1. 若上一個自訂工具範例仍在執行，先到該範例的資料夾執行 `docker compose rm -sf mcpo-custom`，避免容器（Container）名稱重複。
2. 從專案根目錄進入範例資料夾。

```bash
cd OpenWebUI/mcp/自訂MCP_04_整合mcpo部署/範例檔
```

3. 啟動工具。

```bash
docker compose up -d --build mcpo-custom
```

4. 開啟 `http://<樹莓派IP>:8003/docs`，測試 `/add`。
5. 在 Open WebUI 的 **管理員控制台 → 設定 → 外掛功能** 新增類型為 `OpenAPI` 的連線。

| Open WebUI 的安裝方式 | URL |
| --- | --- |
| 橋接網路（Bridge Network） | `http://mcpo-custom:8000` |
| 主機網路 | `http://127.0.0.1:8003` |

6. 在新對話啟用工具，輸入 `請用工具計算 3 加 5。`

**預期結果**：工具呼叫紀錄顯示 `add`，回答為 `8`。

## 更新工具

| 修改內容 | 執行指令 |
| --- | --- |
| `server.py`、`requirements.txt` 或 Dockerfile | `docker compose up -d --build mcpo-custom` |
| `docker-compose.yml` 或 `.env` | `docker compose up -d mcpo-custom` |
| 只想重新啟動，沒有修改設定 | `docker compose restart mcpo-custom` |

<details>
<summary>開發時讓容器直接讀取 <code>server.py</code></summary>

在 `mcpo-custom` 服務加入 `volumes`，將程式資料夾掛載到容器內。

```yaml
    volumes:
      - ./mcpo-custom:/app
```

先執行 `docker compose up -d mcpo-custom` 套用。之後修改 `server.py`，只要執行 `docker compose restart mcpo-custom`。新增套件時仍須重新製作映像檔（Image）。

</details>

## 加上 API 金鑰

範例沒有設定 **應用程式介面（API）** 金鑰（Key），同一個網路內的人都能呼叫 8003 的工具。工具會讀取公司資料時，請加上金鑰。

1. 產生一組隨機文字。

```bash
openssl rand -hex 24
```

2. 執行 `cp .env.example .env` 建立設定檔。已有 `.env` 時略過。
3. 在 `.env` 加入下列內容，替換成剛才產生的文字。

```text
MCPO_API_KEY=貼上隨機文字
```

4. 修改 `docker-compose.yml` 的 `command`。

```yaml
    command: >
      mcpo --port 8000 --api-key ${MCPO_API_KEY} --
      python server.py
```

5. 執行 `docker compose up -d mcpo-custom`。
6. 在 Open WebUI 編輯連線，將「驗證」改成 `Bearer`，並填入相同金鑰。

**預期結果**：沒有金鑰時呼叫工具會得到 `401`，Open WebUI 則能正常使用。`/docs` 仍可查看工具名稱，因此名稱與說明中不要放入機密。

使用橋接網路時，測試完成後可以刪除 `ports` 設定。Open WebUI 仍能透過 `webui-net` 連線，其他電腦則無法直接連到工具。

## 不經過 mcpo 直接連線

Open WebUI 也能直接連接支援 `Streamable HTTP` 的 **模型上下文協定（MCP）** 伺服器（Server）。範例已準備選用服務 `mcp-direct`，使用同一份 `server.py`。

1. 啟動服務。

```bash
docker compose --profile direct up -d --build mcp-direct
```

2. 在 Open WebUI 新增連線，類型選擇 `MCP`。
3. URL 填入 `http://mcp-direct:8000/mcp`，結尾的 `/mcp` 不可省略。
4. 點選「驗證連線」並儲存。

**預期結果**：在新對話啟用這個連線後，模型能使用 `add`。

這項服務沒有開放主機的埠號（Port），只適用於橋接網路。`/mcp` 不是網頁，用瀏覽器開啟時顯示錯誤是正常的。mcpo 與直接連線擇一使用即可，避免模型看到兩組相同工具。

[↑ 回到本章導覽](#自訂-04-部署與維護)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 工具沒有被呼叫 | 確認連線類型與網址正確，並已在對話中啟用工具 |
| 容器不斷重新啟動 | 執行 `docker compose logs --tail 50 mcpo-custom` 查看錯誤 |
| 修改後沒有變化 | 依照[更新工具](#更新工具)的表格執行對應指令 |
| `port is already allocated` | 將 `8003:8000` 左邊改成其他號碼。橋接網路的連線網址不必修改 |
| `cannot import name 'streamablehttp_client'` | 裝到不相容的 MCP 套件。確認 `requirements.txt` 寫成 `mcp<2`，再重新製作映像檔 |
| `project name must not be empty` | 保留設定檔第一行的 `name`，因為 `範例檔` 資料夾名稱全是中文 |

## 自我檢核

- 重新啟動 Raspberry Pi 後，工具仍可使用。
- 加上金鑰後，未授權的呼叫會得到 `401`。
- 修改 `server.py` 後，知道該執行哪個指令。

[⬅️ 自訂 03 整合資料庫](../自訂MCP_03_整合資料庫/README.md) ｜ [🏠 回總覽](../README.md) ｜ [規劃 選擇 MCP 架構 ➔](../MCP_Server_架構規劃.md)
