[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 入門 01 讓模型查詢時間

**學習進度** ｜ **入門 01 讓模型查詢時間** ｜ [入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) ｜ [入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) ｜ [入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) ｜ [入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md)

# 入門 01 讓模型查詢時間

**本章導覽** ｜ [工具如何連接](#工具如何連接) ｜ [開始前的準備](#開始前的準備) ｜ [啟動時間工具](#啟動時間工具) ｜ [先單獨測試工具](#先單獨測試工具) ｜ [連接 Open WebUI](#連接-open-webui) ｜ [在對話中使用](#在對話中使用) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

問模型「現在台北幾點？」，它通常會說自己沒有時鐘，或給出錯誤的時間。本章啟動一個時間工具，讓模型先查詢，再回答。

## 工具如何連接

**模型上下文協定（Model Context Protocol, MCP）** 是模型與外部工具溝通的共同格式。時間工具 `mcp-server-time` 就是一個 MCP 伺服器（Server）。

這個工具只能透過標準輸入輸出（stdio）溝通，沒有網址可以連線。**mcpo** 負責啟動工具，再轉成網頁服務使用的 **OpenAPI** 格式，讓 Open WebUI 連接。

![提問從 Open WebUI 送到模型，模型決定呼叫時間工具，Open WebUI 再透過 mcpo 取得時間並交給模型整理回答](./images/time-query.svg)

模型只負責決定要用哪個工具、填入什麼參數。真正執行工具的是 mcpo。

## 開始前的準備

依你的安裝方式，記下 Open WebUI 連接 mcpo 的網址。

| Open WebUI 的安裝方式 | 連接 mcpo 的網址 |
| --- | --- |
| 橋接網路（Bridge Network），例如[快速部署的選項 2](../../Docker_compose快速部署open-webui/README.md) | `http://mcpo:8000` |
| 主機網路，也就是使用 `--network=host` | `http://127.0.0.1:8000` |

在 Raspberry Pi 執行下列指令，確認有 `webui-net` 網路。已經存在時不會重複建立。

```bash
docker network inspect webui-net >/dev/null 2>&1 || docker network create webui-net
```

## 啟動時間工具

1. 執行下列指令，建立名為 `mcpo` 的容器（Container）。

```bash
docker run -d \
  --name mcpo \
  --network webui-net \
  -p 8000:8000 \
  python:3.11-slim \
  sh -c "pip install --no-cache-dir 'mcp<2' mcpo mcp-server-time && \
         mcpo --port 8000 -- mcp-server-time --local-timezone=Asia/Taipei"
```

2. 查看安裝與啟動訊息。

```bash
docker logs -f mcpo
```

3. 看到 `Uvicorn running on http://0.0.0.0:8000` 後，按 `Ctrl + C` 離開。容器會繼續執行。
4. 在電腦的瀏覽器開啟 `http://<樹莓派IP>:8000/docs`。

**預期結果**：頁面列出 `/get_current_time` 與 `/convert_time` 兩個工具。

| 指令片段 | 用途 |
| --- | --- |
| `-d` | 在背景執行 |
| `--name mcpo` | 容器名稱，同一個 Docker 網路內可當成主機名稱 |
| `-p 8000:8000` | 左邊是 Raspberry Pi 的埠號（Port），右邊是容器內的埠號 |
| `'mcp<2'` | 限制 MCP 套件的版本，避免裝到 mcpo 尚未支援的新版 |
| `--` | 前面是 mcpo 的設定，後面是要啟動的工具 |

## 先單獨測試工具

先確認工具正常，再連接 Open WebUI，出錯時比較容易找到原因。

1. 在 `/docs` 頁面展開 `/get_current_time`。
2. 點選 `Try it out`。
3. 將內容改成下列文字。

```json
{
  "timezone": "Asia/Taipei"
}
```

4. 點選 `Execute`。

**預期結果**：`Response body` 的 `datetime` 顯示目前的台北時間，結尾為 `+08:00`。

## 連接 Open WebUI

1. 以管理員身分登入 Open WebUI。
2. 開啟 **管理員控制台 → 設定 → 外掛功能**。舊版的選單名稱是「外部工具」。
3. 在「工具」區塊新增連線。
4. 將「類型」切換成 `OpenAPI`。新版預設（Default）為 `MCP`，沒有切換就無法連上 mcpo。
5. 依下表填寫。

| 欄位 | 填入內容 |
| --- | --- |
| URL | [開始前的準備](#開始前的準備)記下的網址 |
| 驗證 | 無 |
| 名稱 | `時間工具` |
| 描述 | `取得目前時間與換算時區` |

6. 點選「驗證連線」，確認成功。
7. 儲存設定。

## 在對話中使用

1. 開啟新對話，選擇支援工具呼叫的模型。
2. 點選輸入框的「外掛功能」圖示，開啟 `時間工具`。
3. 輸入 `請用工具查詢台北現在幾點，並換算成東京時間。`
4. 展開回答上方的工具呼叫紀錄。

**預期結果**：紀錄中有 `get_current_time` 或 `convert_time`，回答的時間與手機時鐘一致，東京比台北快一小時。

> 新版 Open WebUI 內建時間工具。紀錄中若是其他名稱，表示模型用了內建工具，而不是你剛啟動的 mcpo。測試時可在模型設定中暫時關閉「內建工具」。

[↑ 回到本章導覽](#入門-01-讓模型查詢時間)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `container name "/mcpo" is already in use` | 先執行 `docker rm -f mcpo` 移除舊容器，再重新建立 |
| `port is already allocated` | 8000 已被使用。將 `-p` 左邊改成其他號碼，例如 `-p 8010:8000` |
| `/docs` 能開啟，但 Open WebUI 驗證失敗 | 檢查連線類型是否為 `OpenAPI`，以及網址是否符合安裝方式 |
| 使用 `http://localhost:8000` 失敗 | 橋接網路中的 `localhost` 是 Open WebUI 容器自己，請改用 `http://mcpo:8000` |
| 模型沒有呼叫工具 | 確認對話中已開啟工具，並在提問中寫明「請用工具查詢」 |
| 模型顯示一段 JSON，卻沒有執行 | 將「函式呼叫」改成「舊版」，或換用支援工具呼叫的模型 |

> 舊教材中的 `MCP_ENABLE=true` 可以刪除。目前的 Open WebUI 沒有這個設定，加不加都不影響工具連線。

## 自我檢核

- `/docs` 能查到正確的台北時間。
- 工具呼叫紀錄中能找到 `get_current_time` 或 `convert_time`。
- 能說明 mcpo 在 Open WebUI 與 MCP 伺服器之間的工作。

[🏠 回總覽](./README.md) ｜ [入門 02 製作 mcpo 映像檔 ➔](./使用Dockerfile建立MCPO.md)
