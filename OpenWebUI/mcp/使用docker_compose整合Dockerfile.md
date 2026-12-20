[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 入門 03 用 Docker Compose 管理 mcpo

**學習進度** ｜ [入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) ｜ [入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) ｜ **入門 03 用 Docker Compose 管理 mcpo** ｜ [入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) ｜ [入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md)

# 入門 03 用 Docker Compose 管理 mcpo

**本章導覽** ｜ [認識專案檔案](#認識專案檔案) ｜ [啟動服務](#啟動服務) ｜ [常用指令](#常用指令) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

容器（Container）的名稱、網路與埠號（Port）都寫在指令裡，日後很難記得當初怎麼設定。**Docker Compose** 把這些設定存成一個檔案，用一個指令就能啟動或更新服務。

完整檔案放在[實作範例](./實作範例/使用docker_compose整合Dockerfile/README.md)。

## 認識專案檔案

| 檔案 | 用途 |
| --- | --- |
| [`docker-compose.yml`](./實作範例/使用docker_compose整合Dockerfile/docker-compose.yml) | 設定容器名稱、網路與埠號 |
| [`mcpo/Dockerfile`](./實作範例/使用docker_compose整合Dockerfile/mcpo/Dockerfile) | 製作映像檔（Image），內容與上一章相同 |

```yaml
name: mcpo-project # 專案名稱，資料夾名稱全是中文時必須自行指定

services:
  mcpo:
    build: ./mcpo
    image: mcpo
    container_name: mcpo
    restart: always
    networks:
      - webui-net
    ports:
      - "8000:8000"

networks:
  webui-net:
    external: true # 使用事先建立的網路
```

| 設定 | 用途 |
| --- | --- |
| `name` | 專案名稱。省略時 Compose 會使用資料夾名稱 |
| `build: ./mcpo` | 用 `mcpo` 資料夾內的 Dockerfile 製作映像檔 |
| `image: mcpo` | 指定製作後的映像檔名稱 |
| `restart: always` | Raspberry Pi 重新開機後自動啟動 |
| `external: true` | 使用已經存在的網路，與 Open WebUI 相連 |

## 啟動服務

1. 移除先前用 `docker run` 建立的容器。

```bash
docker rm -f mcpo
```

2. 從專案根目錄進入範例資料夾。

```bash
cd OpenWebUI/mcp/實作範例/使用docker_compose整合Dockerfile
```

3. 製作映像檔並啟動。

```bash
docker compose up -d --build
```

4. 查看狀態。

```bash
docker compose ps
```

5. 在瀏覽器開啟 `http://<樹莓派IP>:8000/docs`。

**預期結果**：`mcpo` 的狀態為 `Up`，頁面列出兩個時間工具。

## 常用指令

以下指令都要在 `docker-compose.yml` 所在的資料夾執行。

| 想做的事 | 指令 |
| --- | --- |
| 查看最近的訊息 | `docker compose logs --tail 50 mcpo` |
| 修改 `docker-compose.yml` 後套用 | `docker compose up -d` |
| 修改 Dockerfile 後套用 | `docker compose up -d --build` |
| 停止並移除容器 | `docker compose down` |

> `docker compose restart` 只會重新啟動原有容器，不會套用修改後的設定檔。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `network webui-net declared as external, but could not be found` | 依照[準備步驟](./open-webui如何使用MCP.md#開始前的準備)建立網路 |
| `container name "/mcpo" is already in use` | 執行 `docker rm -f mcpo` 後再啟動 |
| `project name must not be empty` | 資料夾名稱全是中文。保留設定檔第一行的 `name` |

## 自我檢核

- 能用 `docker compose up -d --build` 啟動時間工具。
- 將主機埠號改成 `8010` 並套用後，`http://<樹莓派IP>:8010/docs` 可以開啟。

[⬅️ 入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) ｜ [🏠 回總覽](./README.md) ｜ [入門 04 整合 Open WebUI 與 Cloudflare Tunnel ➔](./整合使用open-webui和cloudflare_tunnel.md)
