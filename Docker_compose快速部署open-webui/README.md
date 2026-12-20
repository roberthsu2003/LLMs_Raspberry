[🏠 課程總覽](../README.md) › Docker Compose 部署

# 使用 Docker Compose 部署 Open WebUI

用 `docker run` 安裝 Open WebUI 後，換一台機器或修改設定時，必須重新找出當時輸入的長指令。**Docker Compose** 把這些設定存成一個檔案，之後只要執行 `docker compose up -d`，就能重現相同環境。

本單元提供可直接使用的設定檔，從區域網路使用到公開網址都有對應做法。

## 先備知識與環境需求

- Raspberry Pi 已[安裝 Docker](../Docker/raspberry安裝docker.md)與 [Ollama](../ollama安裝流程說明/README.md)，並至少下載一個模型。
- 能透過終端機連線到 Raspberry Pi。
- 需要公開網址時，已準備網域並[建立 Cloudflare Tunnel](../tunnel/cloudflare_tunnel.md#步驟二建立-tunnel)。

## 選擇部署方式

| 方式 | 適合的情況 | 設定檔 |
| --- | --- | --- |
| [選項 0：加入 Gemini 雲端模型](./實作專案內容/選項0/README.md) | 只在區域網路使用，並需要雲端模型 | [`compose.yaml`](./實作專案內容/選項0/compose.yaml) |
| [選項 1：主機網路與公開網址](./實作專案內容/選項1/README.md) | 希望設定最少，不打算加入其他服務 | [`compose.yaml`](./實作專案內容/選項1/compose.yaml) |
| [選項 2：橋接網路與公開網址](./實作專案內容/選項2/README.md) | 日後會加入 MCP 等服務，**多數情況建議使用** | [`compose.yaml`](./實作專案內容/選項2/compose.yaml) |
| [選項 3：加入 MCP 工具](../OpenWebUI/mcp/整合使用open-webui和cloudflare_tunnel.md) | 讓模型查詢時間或使用外部工具 | [MCP 單元的範例](../OpenWebUI/mcp/實作範例/整合使用open-webui和cloudflare_tunnel/README.md) |

<details>
<summary>原本的選項 4 與選項 5（Pipeline）</summary>

官方已停止維護 Pipeline Server，也不再修補安全性問題，因此移除這兩種部署方式。

- 想建立多步驟流程，請使用 [Open WebUI 內建的 Pipe 函式](../OpenWebUI/pipeline/README.md)，不需要增加容器（Container）。
- 已經部署舊版時，請依照[搬移步驟](../OpenWebUI/pipeline/Pipeline_02_整合Cloudflare/README.md)備份並停用。
- 原本使用選項 5 時，可部署選項 3，再安裝 Pipe 函式。

</details>

### 主機網路與橋接網路的差別

| 比較 | 主機網路（Host Network） | 橋接網路（Bridge Network） |
| --- | --- | --- |
| 比喻 | 住在同一間房子 | 各有房間，用名字互相聯絡 |
| 連到 Ollama | `http://127.0.0.1:11434` | `http://host.docker.internal:11434` |
| 連到 Open WebUI | `http://127.0.0.1:8080` | `http://open-webui:8080` |
| Ollama 設定 | 不需修改 | 需要接受來自容器的連線 |
| 加入其他服務 | 要自行避免埠號（Port）重複 | 容器可用服務名稱互相連線 |

## 快速開始

以下以選項 2 為例。

1. 下載本專案並進入資料夾。

```bash
git clone https://github.com/roberthsu2003/LLMs_Raspberry.git
cd LLMs_Raspberry/Docker_compose快速部署open-webui/實作專案內容/選項2
```

2. 建立資料 Volume。已經存在時，不會影響原有資料。

```bash
docker volume create open-webui
```

3. 建立網路。已經存在時會直接略過。

```bash
docker network inspect webui-net >/dev/null 2>&1 || docker network create webui-net
```

4. 依照[選項 2 的步驟](./實作專案內容/選項2/README.md#啟動服務)填寫 `.env` 並啟動。

**預期結果**：在同一個區域網路開啟 `http://<樹莓派IP>:8080`，能看到 Open WebUI 的註冊或登入畫面。

> 第一個註冊的帳號會成為管理員。請先在區域網路完成註冊，再開放公開網址。

## 日常管理

下列指令都要在 `compose.yaml` 所在的資料夾執行。

| 想做的事 | 指令 |
| --- | --- |
| 查看服務狀態 | `docker compose ps` |
| 查看 Open WebUI 紀錄 | `docker compose logs --tail 50 open-webui` |
| 修改 `.env` 後重新套用 | `docker compose up -d` |
| 停止並移除容器，保留資料 | `docker compose down` |

### 備份資料

帳號、對話與函式都存放在 `open-webui` Volume。更新前請先備份。

1. 停止 Open WebUI，避免備份時資料仍在變動。

```bash
docker compose stop open-webui
```

2. 將資料壓縮到目前的資料夾。

```bash
docker run --rm -v open-webui:/data:ro -v "$PWD":/backup alpine \
  tar czf /backup/open-webui-backup.tar.gz -C /data .
```

3. 確認檔案存在，而且大小不是 0。

```bash
ls -lh open-webui-backup.tar.gz
```

4. 重新啟動。

```bash
docker compose start open-webui
```

> 備份檔包含對話與金鑰（Key）。請移到安全的位置，不可上傳到 GitHub。

### 更新版本

1. 完成上方的備份。
2. 下載新版映像檔（Image）。

```bash
docker compose pull
```

3. 使用新版重新建立容器。

```bash
docker compose up -d
```

**預期結果**：`docker compose ps` 顯示 `healthy`，登入後仍有原本的對話。第一次啟動新版可能需要等待資料更新。

### 改用另一個選項

各選項使用相同的容器名稱與資料，不能同時執行。

1. 在目前使用的資料夾執行 `docker compose down`。
2. 進入新選項的資料夾。
3. 依照該選項的步驟啟動。

帳號與對話會保留。若改變網路方式，也要修改 Cloudflare 的服務網址。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `external volume "open-webui" not found` | 執行 `docker volume create open-webui` |
| `network webui-net declared as external, but could not be found` | 執行[快速開始](#快速開始)的第 3 步 |
| `container name "/open-webui" is already in use` | 先在舊資料夾執行 `docker compose down`。若容器由 `docker run` 建立，執行 `docker stop open-webui` 與 `docker rm open-webui`，Volume 內的資料會保留 |
| 登入後沒有原本的對話 | 用 `docker volume ls` 找出舊 Volume，再修改 `compose.yaml` 的名稱 |
| 每次更新後都要重新登入 | 在 `.env` 設定固定的 `WEBUI_SECRET_KEY` |
| 模型選單沒有 Ollama 模型 | 查看該選項頁面的常見問題 |
| 修改 `compose.yaml` 的模型網址沒有作用 | 曾在網頁儲存連線時，會以網頁設定為準。請到 **管理員控制台 → 設定 → 連線** 修改 |

[🏠 回課程總覽](../README.md)
