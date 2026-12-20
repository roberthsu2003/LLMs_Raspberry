[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 入門 05 同時使用多個工具

**學習進度** ｜ [入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) ｜ [入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) ｜ [入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) ｜ [入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) ｜ **入門 05 同時使用多個工具**

# 入門 05 同時使用多個工具

**本章導覽** ｜ [認識設定檔](#認識設定檔) ｜ [啟動服務](#啟動服務) ｜ [連接 Open WebUI](#連接-open-webui) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

出差前想同時確認當地時間與天氣，就需要兩個工具。mcpo 可以讀取一份 `config.json`，在同一個容器（Container）中啟動多個 **模型上下文協定（MCP）** 伺服器（Server），再用不同路徑分開。

![同一個 mcpo 用 /time 與 /weather 兩個路徑，分別連到時間工具與天氣工具](./images/multi-server.svg)

## 認識設定檔

完整檔案放在[實作範例](./實作範例/同時安裝多個MCP_Server/README.md)。

| 檔案 | 用途 |
| --- | --- |
| [`compose.yaml`](./實作範例/同時安裝多個MCP_Server/compose.yaml) | 啟動 Open WebUI、mcpo 與 Cloudflare Tunnel |
| [`mcpo-server/Dockerfile`](./實作範例/同時安裝多個MCP_Server/mcpo-server/Dockerfile) | 安裝兩個工具 |
| [`mcpo-server/config.json`](./實作範例/同時安裝多個MCP_Server/mcpo-server/config.json) | 列出要啟動的工具 |

```json
{
  "mcpServers": {
    "time": {
      "command": "python",
      "args": ["-m", "mcp_server_time", "--local-timezone=Asia/Taipei"]
    },
    "weather": {
      "command": "python",
      "args": ["-m", "mcp_weather_server"]
    }
  }
}
```

- `time` 與 `weather` 是自訂名稱，會成為網址的一部分。
- `command` 與 `args` 合起來，就是啟動工具的指令。
- 安裝新工具時，要同時修改 Dockerfile 的套件清單與 `config.json`。

Dockerfile 最後一行改用 `--config` 讀取這份清單。

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# "mcp<2" 限制版本，避免裝到 mcpo 尚未支援的新版
RUN pip install --no-cache-dir "mcp<2" mcpo mcp-server-time mcp_weather_server

COPY config.json .

EXPOSE 8000

CMD ["mcpo", "--port", "8000", "--config", "/app/config.json"]
```

## 啟動服務

1. 停止上一章的服務。在上一章的範例資料夾執行下列指令。

```bash
docker compose down
```

2. 從專案根目錄進入本章的範例資料夾。

```bash
cd OpenWebUI/mcp/實作範例/同時安裝多個MCP_Server
```

3. 啟動 Open WebUI 與 mcpo。

```bash
docker compose up -d --build open-webui mcpo
```

需要對外連線時，先依照[上一章的說明](./整合使用open-webui和cloudflare_tunnel.md#設定-cloudflare-tunnel)建立 `.env`，再執行 `docker compose up -d --build`。

4. 分別開啟下列網址。

- `http://<樹莓派IP>:8000/time/docs`
- `http://<樹莓派IP>:8000/weather/docs`

**預期結果**：時間頁面有 `/get_current_time`，天氣頁面有 `/get_current_weather`。

> `http://<樹莓派IP>:8000/docs` 不會列出工具，這是正常現象。每個工具的說明都在自己的路徑下。

## 連接 Open WebUI

依照[連接 Open WebUI](./open-webui如何使用MCP.md#連接-open-webui)的步驟，新增兩個類型為 `OpenAPI` 的連線。原本指向 `http://mcpo:8000` 的連線可以刪除。

| 名稱 | URL | 描述 |
| --- | --- | --- |
| `時間工具` | `http://mcpo:8000/time` | 取得目前時間與換算時區 |
| `天氣工具` | `http://mcpo:8000/weather` | 查詢各地天氣與空氣品質 |

Open WebUI 使用主機網路時，將 `mcpo` 改成 `127.0.0.1`。

在對話中開啟兩個工具，輸入 `我明天要去東京出差，請用工具查詢東京現在的時間與天氣。`

**預期結果**：工具呼叫紀錄同時出現時間與天氣工具，回答包含東京時間與氣溫。

> 開啟太多工具會增加模型的負擔，也容易選錯。每次對話只開啟需要的工具。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 修改 `config.json` 後沒有變化 | 檔案已複製進映像檔（Image），請執行 `docker compose up -d --build mcpo` |
| mcpo 無法啟動並出現 `JSON` 錯誤 | 檢查逗號與引號。最後一個項目後方不可有逗號 |
| 天氣工具沒有資料 | 確認 Raspberry Pi 能連上網際網路，再到 `/weather/docs` 單獨測試 |

## 自我檢核

- 兩個 `/docs` 頁面都能成功執行工具。
- 一次提問能取得時間與天氣。
- 能指出新增第三個工具時要修改哪兩個檔案。

[⬅️ 入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) ｜ [🏠 回總覽](./README.md) ｜ [自訂 00 認識 FastMCP ➔](./自訂MCP_00_認識FastMCP.md)
