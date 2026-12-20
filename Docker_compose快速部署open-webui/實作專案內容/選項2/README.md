[課程總覽](../../../README.md) › [Docker Compose 部署](../../README.md) › 選項 2：橋接網路與公開網址

**部署方式** ｜ [選項 0：加入 Gemini 雲端模型](../選項0/README.md) ｜ [選項 1：主機網路與公開網址](../選項1/README.md) ｜ **選項 2：橋接網路與公開網址**

# 選項 2：橋接網路與公開網址

**本章導覽** ｜ [準備工作](#準備工作) ｜ [啟動服務](#啟動服務) ｜ [讀懂設定檔](#讀懂設定檔) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

團隊想從外部使用 Open WebUI，日後還可能加入 MCP 等服務時，適合使用橋接網路。每項服務各自在容器（Container）中執行，並透過 **服務名稱** 互相連線。

![外部使用者經由 cloudflared 容器連到 Open WebUI 容器，再透過 host.docker.internal 連到 Ollama](../../images/bridge-network.svg)

在容器中，`127.0.0.1` 代表容器自己，不是 Raspberry Pi。因此連線時要使用下列名稱。

| 從哪裡 | 連到哪裡 | 使用的網址 |
| --- | --- | --- |
| cloudflared 容器 | Open WebUI 容器 | `http://open-webui:8080` |
| Open WebUI 容器 | Raspberry Pi 上的 Ollama | `http://host.docker.internal:11434` |
| 區域網路的電腦 | Open WebUI | `http://<樹莓派IP>:8080` |

## 準備工作

1. 設定 [Ollama 接受其他裝置的連線](../../../ollama安裝流程說明/開放其他裝置連線.md#raspberry-pi-與-linux)。
2. [建立 Cloudflare Tunnel](../../../tunnel/cloudflare_tunnel.md#步驟二建立-tunnel)，複製安裝指令中的權杖（Token）。權杖通常以 `eyJ` 開頭。
3. 依照[快速開始](../../README.md#快速開始)建立 Volume 與網路。

> 完成第 1 步後，同一個區域網路的裝置也能使用 Ollama。請勿在路由器開放 11434，也不要為它設定公開網址。

## 啟動服務

### 設定金鑰與權杖

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker_compose快速部署open-webui/實作專案內容/選項2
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

1. 在 Cloudflare [設定公開網址](../../../tunnel/cloudflare_tunnel.md#步驟三設定公開網址)，**Service URL** 填入 `http://open-webui:8080`。
2. 啟動 Cloudflare Tunnel。

```bash
docker compose up -d
```

3. 查看連線紀錄。

```bash
docker compose logs --tail 20 cloudflared
```

**預期結果**：紀錄出現 `Registered tunnel connection`。使用手機行動網路開啟公開網址，登入後能選擇 Ollama 模型。

## 讀懂設定檔

```yaml
name: open-webui-bridge

services:
  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: open-webui
    restart: always
    networks:
      - webui-net
    ports:
      - "8080:8080" # 區域網路可用 http://<樹莓派IP>:8080 開啟
    volumes:
      - open-webui:/app/backend/data # 帳號、對話與設定
    environment:
      OLLAMA_BASE_URL: http://host.docker.internal:11434
      WEBUI_SECRET_KEY: ${WEBUI_SECRET_KEY:-} # 登入用的金鑰，留空時自動產生
    extra_hosts:
      - "host.docker.internal:host-gateway" # 讓容器連到 Raspberry Pi 上的 Ollama

  cloudflared:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared
    restart: unless-stopped
    networks:
      - webui-net
    command: tunnel run --token ${CLOUDFLARE_TOKEN:?請先在 .env 填入 Cloudflare 權杖}

volumes:
  open-webui:
    external: true # 使用事先建立的 Volume，避免誤刪資料

networks:
  webui-net:
    external: true # 使用事先建立的網路
```

| 設定 | 用途 |
| --- | --- |
| `networks` | 讓兩個容器加入同一個網路，才能使用服務名稱 |
| `ports` | 將 Raspberry Pi 的 8080 連到容器的 8080 |
| `extra_hosts` | 讓容器認得 `host.docker.internal`，不可移除 |
| `external: true` | 使用事先建立的網路與 Volume，執行 `docker compose down -v` 也不會刪除 |

## 自己改改看

Raspberry Pi 的 8080 已被使用時，可以改用 3000。

1. 將 `ports` 改成 `"3000:8080"`。左邊是 Raspberry Pi，右邊是容器。
2. 執行 `docker compose up -d`。

**預期結果**：區域網路改用 `http://<樹莓派IP>:3000`。Cloudflare 仍使用 `open-webui:8080`，因為容器內的埠號（Port）沒有改變。

[↑ 回到本章導覽](#選項-2橋接網路與公開網址)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 公開網址出現 `502` | Cloudflare 的服務網址應填 `open-webui:8080`，不可使用 `127.0.0.1` |
| `cloudflared` 不斷重新啟動 | 重新複製完整權杖，不要包含安裝指令的其他文字 |
| 選單沒有 Ollama 模型 | 執行下方指令，檢查容器能否連到 Ollama |
| 區域網路可用，公開網址無法開啟 | 查看 `cloudflared` 紀錄，並確認 Cloudflare 的連線狀態 |

```bash
docker compose exec open-webui curl http://host.docker.internal:11434/api/tags
```

**預期結果**：顯示已下載的模型。出現 `Connection refused` 時，重新檢查 `OLLAMA_HOST` 並重新啟動 Ollama。

## 自我檢核

- 能從外部網路登入，並使用 Ollama 模型。
- 能說明為什麼 Cloudflare 不能使用 `127.0.0.1:8080`。
- `git status` 沒有顯示 `.env`。

需要加入工具時，可繼續閱讀[整合 MCP 與 Cloudflare Tunnel](../../../OpenWebUI/mcp/整合使用open-webui和cloudflare_tunnel.md)。

[⬅️ 選項 1：主機網路與公開網址](../選項1/README.md) ｜ [🏠 回總覽](../../README.md)
