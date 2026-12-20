[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 入門 04 整合 Open WebUI 與 Cloudflare Tunnel

**學習進度** ｜ [入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) ｜ [入門 02 製作 mcpo 映像檔](./使用Dockerfile建立MCPO.md) ｜ [入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) ｜ **入門 04 整合 Open WebUI 與 Cloudflare Tunnel** ｜ [入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md)

# 入門 04 整合 Open WebUI 與 Cloudflare Tunnel

**本章導覽** ｜ [認識設定檔](#認識設定檔) ｜ [準備網路與資料](#準備網路與資料) ｜ [設定 Cloudflare Tunnel](#設定-cloudflare-tunnel) ｜ [啟動並驗收](#啟動並驗收) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

Open WebUI、時間工具與對外連線分別啟動時，容易漏掉其中一個。本章用一份設定檔管理三項服務，讓你離開辦公室後也能從瀏覽器使用。

![瀏覽器經 Cloudflare Tunnel 連到 Open WebUI，再由 Open WebUI 透過 mcpo 使用時間工具](./images/compose-network.svg)

三個容器（Container）都在 `webui-net` 網路，彼此使用服務名稱連線。對外只需開放 Open WebUI，**不要替 mcpo 建立公開網址**。

## 認識設定檔

完整檔案放在[實作範例](./實作範例/整合使用open-webui和cloudflare_tunnel/README.md)。

```yaml
name: mcp-webui # 專案名稱，資料夾名稱全是中文時必須自行指定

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

  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: open-webui
    restart: always
    networks:
      - webui-net
    ports:
      - "8080:8080"
    volumes:
      - open-webui:/app/backend/data
    environment:
      OLLAMA_BASE_URL: http://host.docker.internal:11434
    extra_hosts:
      - "host.docker.internal:host-gateway" # 讓容器連到 Raspberry Pi 上的 Ollama

  cloudflared:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared
    restart: unless-stopped
    networks:
      - webui-net
    command: tunnel run --token ${CLOUDFLARE_TOKEN} # 權杖寫在 .env

volumes:
  open-webui:
    external: true # 使用事先建立的 Volume，保留原有帳號與對話

networks:
  webui-net:
    external: true # 使用事先建立的網路
```

| 連線 | 使用的網址 |
| --- | --- |
| Cloudflare Tunnel 連到 Open WebUI | `http://open-webui:8080` |
| Open WebUI 連到 mcpo | `http://mcpo:8000` |
| Open WebUI 連到 Raspberry Pi 上的 Ollama | `http://host.docker.internal:11434` |

## 準備網路與資料

1. 確認 `webui-net` 網路存在。

```bash
docker network inspect webui-net >/dev/null 2>&1 || docker network create webui-net
```

2. 確認保存 Open WebUI 資料的 Docker Volume 存在。已有資料時不會被覆寫。

```bash
docker volume create open-webui
```

3. 列出執行中的容器。

```bash
docker ps
```

4. 若已有 `open-webui`、`cloudflared` 或 `mcpo`，到原本的專案資料夾執行 `docker compose down`。用 `docker run` 建立的容器，改用 `docker rm -f 容器名稱` 移除。

> 帳號與對話保存在 Volume，移除容器不會刪除。執行 `docker compose down` 時 **不要加上 `-v`**。

## 設定 Cloudflare Tunnel

還沒有權杖（Token）時，請先完成[遠端連線教學](../../tunnel/cloudflare_tunnel.md)。

1. 進入範例資料夾。

```bash
cd OpenWebUI/mcp/實作範例/整合使用open-webui和cloudflare_tunnel
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 用 `nano .env` 開啟檔案，在 `CLOUDFLARE_TOKEN=` 後方貼上權杖。
4. 在 Cloudflare 將公開網址的服務設為 `http://open-webui:8080`。

> `.env` 含有權杖，不可上傳到 GitHub 或放進截圖。權杖一旦公開，請到 Cloudflare 更換。

## 啟動並驗收

1. 啟動三項服務。

```bash
docker compose up -d --build
```

暫時不需要對外連線時，改用 `docker compose up -d --build open-webui mcpo`。

2. 執行 `docker compose ps`，確認服務都是 `Up`。
3. 開啟 `http://<樹莓派IP>:8080`，確認能登入並看到原有對話。
4. 依照[連接 Open WebUI](./open-webui如何使用MCP.md#連接-open-webui)的步驟，將工具網址設為 `http://mcpo:8000`。
5. 用手機行動網路開啟 Cloudflare 的公開網址，詢問 `請用工具查詢台北現在幾點。`

**預期結果**：手機能登入 Open WebUI，工具呼叫紀錄顯示 `get_current_time`。

[↑ 回到本章導覽](#入門-04-整合-open-webui-與-cloudflare-tunnel)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `cloudflared` 不斷重新啟動 | 執行 `docker compose logs --tail 30 cloudflared`，並檢查 `.env` 的權杖 |
| 公開網址顯示 `502 Bad Gateway` | 確認 Cloudflare 的服務網址是 `http://open-webui:8080`，不是 `localhost` |
| 看不到 Ollama 模型 | 確認 Ollama 允許容器連線，並檢查 `OLLAMA_BASE_URL` |
| 原有帳號與對話不見 | 執行 `docker volume ls`，確認先前使用的 Volume 名稱是否為 `open-webui` |

## 自我檢核

- 三項服務的狀態都是 `Up`。
- 從外部網路能使用時間工具。
- Cloudflare 沒有設定指向 `mcpo` 的公開網址。

[⬅️ 入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) ｜ [🏠 回總覽](./README.md) ｜ [入門 05 同時使用多個工具 ➔](./同時安裝多個MCP_Server.md)
