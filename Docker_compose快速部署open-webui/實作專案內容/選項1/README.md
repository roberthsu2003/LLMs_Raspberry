[課程總覽](../../../README.md) › [Docker Compose 部署](../../README.md) › 選項 1：主機網路與公開網址

**部署方式** ｜ [選項 0：加入 Gemini 雲端模型](../選項0/README.md) ｜ **選項 1：主機網路與公開網址** ｜ [選項 2：橋接網路與公開網址](../選項2/README.md)

# 選項 1：主機網路與公開網址

**本章導覽** ｜ [準備工作](#準備工作) ｜ [啟動服務](#啟動服務) ｜ [讀懂設定檔](#讀懂設定檔) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

只需要 Open WebUI 與公開網址時，主機網路的設定最少。容器（Container）直接使用 Raspberry Pi 的網路，三項服務都能透過 `127.0.0.1` 互相連線。

![外部使用者經由 cloudflared 連到本機 8080 的 Open WebUI，再連到本機 11434 的 Ollama](../../images/host-network.svg)

日後打算加入 MCP 等服務時，建議改用[選項 2](../選項2/README.md)。

## 準備工作

1. [建立 Cloudflare Tunnel](../../../tunnel/cloudflare_tunnel.md#步驟二建立-tunnel)，複製安裝指令中的權杖（Token）。權杖通常以 `eyJ` 開頭。
2. 建立資料 Volume。已經存在時，不會影響原有資料。

```bash
docker volume create open-webui
```

## 啟動服務

### 設定金鑰與權杖

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker_compose快速部署open-webui/實作專案內容/選項1
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 產生登入用的金鑰（Key），並複製顯示的文字。

```bash
openssl rand -hex 32
```

4. 執行 `nano .env`，填入 Cloudflare 權杖與上一步的文字。

```text
CLOUDFLARE_TOKEN=你的 Cloudflare 權杖
WEBUI_SECRET_KEY=上一步產生的文字
```

### 先建立管理員帳號

1. 只啟動 Open WebUI。

```bash
docker compose up -d open-webui
```

2. 在區域網路開啟 `http://<樹莓派IP>:8080`。
3. 註冊第一個帳號。這個帳號會成為管理員。

### 開放公開網址

1. 在 Cloudflare [設定公開網址](../../../tunnel/cloudflare_tunnel.md#步驟三設定公開網址)，**Service URL** 填入 `http://127.0.0.1:8080`。
2. 啟動 Cloudflare Tunnel。

```bash
docker compose up -d
```

3. 查看連線紀錄。

```bash
docker compose logs --tail 20 cloudflared
```

**預期結果**：紀錄出現 `Registered tunnel connection`。使用手機行動網路開啟公開網址，能看到登入畫面。

## 讀懂設定檔

```yaml
name: open-webui-host

services:
  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: open-webui
    restart: always
    network_mode: host # 直接使用 Raspberry Pi 的網路
    volumes:
      - open-webui:/app/backend/data # 帳號、對話與設定
    environment:
      OLLAMA_BASE_URL: http://127.0.0.1:11434
      WEBUI_SECRET_KEY: ${WEBUI_SECRET_KEY:-} # 登入用的金鑰，留空時自動產生

  cloudflared:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared
    restart: unless-stopped
    network_mode: host
    command: tunnel run --token ${CLOUDFLARE_TOKEN:?請先在 .env 填入 Cloudflare 權杖}

volumes:
  open-webui:
    external: true # 使用事先建立的 Volume，避免誤刪資料
```

| 設定 | 用途 |
| --- | --- |
| `network_mode: host` | 使用 Raspberry Pi 的網路，因此不需要 `ports` |
| `OLLAMA_BASE_URL` | Ollama 與容器共用網路，可使用 `127.0.0.1` |
| `external: true` | 使用事先建立的 Volume，執行 `docker compose down -v` 也不會刪除 |
| `command` | 使用 `.env` 的權杖連到 Cloudflare |

[↑ 回到本章導覽](#選項-1主機網路與公開網址)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 公開網址出現 `502` | 先確認 `http://<樹莓派IP>:8080` 能開啟，再檢查 Cloudflare 的服務網址 |
| `cloudflared` 不斷重新啟動 | 重新複製完整權杖，不要包含安裝指令的其他文字 |
| `address already in use` | 8080 已被其他程式使用，執行 `sudo ss -ltnp` 找出該程式 |
| 選單沒有 Ollama 模型 | 在 Raspberry Pi 執行 `curl http://127.0.0.1:11434/api/tags`，確認 Ollama 已啟動 |
| 在 Mac 或 Windows 無法開啟 | Docker Desktop 的主機網路行為不同，請改用選項 2 |

## 自我檢核

- 能從區域網路與外部網路登入 Open WebUI。
- 能說明為什麼設定檔沒有 `ports`。
- `git status` 沒有顯示 `.env`。

[⬅️ 選項 0：加入 Gemini 雲端模型](../選項0/README.md) ｜ [🏠 回總覽](../../README.md) ｜ [選項 2：橋接網路與公開網址 ➔](../選項2/README.md)
