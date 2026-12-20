[課程總覽](../../../README.md) › [流程設計總覽](../README.md) › 02 停用舊服務並保留對外連線

**學習進度** ｜ [00 認識流程與相容介面](../Pipeline_00_認識Pipeline/README.md) ｜ [01 第一個多步驟流程](../Pipeline_01_第一個Pipeline/README.md) ｜ **02 停用舊服務並保留對外連線** ｜ [03 改寫維基百科流程](../Pipeline_03_程式碼實作/README.md) ｜ [04 測試與除錯](../Pipeline_測試與Debug.md) ｜ [05 舊程式對照與常見問題](../Pipeline_完整教學指南.md)

# 02 停用舊服務並保留對外連線

**本章導覽** ｜ [為什麼需要搬移](#為什麼需要搬移) ｜ [搬移步驟](#搬移步驟) ｜ [保留對外連線](#保留對外連線) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

已經使用 Pipeline Server 的環境，應該搬到 Open WebUI 的函式（Function）。本章說明如何先備份、改寫並確認新功能，再停用舊服務，同時保留 Cloudflare Tunnel 的對外連線。

沒有安裝過 Pipeline Server 時，可直接閱讀[下一章](../Pipeline_03_程式碼實作/README.md)。

## 為什麼需要搬移

- 官方已停止維護 Pipelines，日後發現安全性問題也不會修補。
- 持有金鑰（Key）的人可以上傳並執行任何 Python 程式。舊教材使用的預設金鑰 `0p3n-w3bu!` 是公開資訊。
- 舊教材的設定會開放 9099 埠號（Port），同一個網路內的人都可能連線。

> 若曾把 9099 公開到網際網路，又沒有更換預設金鑰，請先停止 `pipelines` 容器（Container），再檢查伺服器（Server）是否有不明程式，並更換存放在其中的金鑰。

## 搬移步驟

![依序盤點與備份、改寫並測試、停用連線、停止舊容器，最後確認對外連線](../images/migration-steps.svg)

### 盤點與備份

1. 列出目前安裝的程式。

```bash
docker exec pipelines ls /app/pipelines
```

2. 將程式與設定備份到目前的資料夾。

```bash
docker cp pipelines:/app/pipelines ./pipelines-backup
```

3. 執行 `ls pipelines-backup`，確認能看到自己的 `.py` 檔案。

> 備份中的 `valves.json` 可能含有金鑰，不可上傳到 GitHub。

### 改寫並測試

1. 依照 [05 舊程式對照](../Pipeline_完整教學指南.md)改寫每個程式。
2. 在 Open WebUI 的 **管理員控制台 → 函式** 新增並啟用新函式。
3. 使用相同的提問，比較新舊功能的回答。

### 停用舊服務

1. 在 Open WebUI 開啟 **管理員控制台 → 設定 → 連線**。
2. 關閉網址含有 `9099` 的連線。
3. 停止舊容器。這時還沒有刪除資料。

```bash
docker stop pipelines
```

4. 使用 Open WebUI 一段時間，確認所有功能正常。發現遺漏時，可以用 `docker start pipelines` 暫時恢復。
5. 確認不再需要後，移除容器。

```bash
docker rm pipelines
```

**預期結果**：`docker ps` 沒有 `pipelines`，模型選單仍有改寫後的新函式。

6. 從原本的 `docker-compose.yml` 刪除 `pipelines` 服務，避免下次啟動時重新建立。

<details>
<summary>刪除舊程式的 Docker Volume</summary>

> 下列指令會 **永久刪除** 舊程式與設定。請先確認備份可以開啟。

先找出 Volume 的完整名稱。

```bash
docker volume ls --filter name=pipelines
```

再將名稱填入下方指令。

```bash
docker volume rm 完整名稱
```

</details>

## 保留對外連線

新的設定檔只有 Open WebUI 與 Cloudflare Tunnel，流程直接在 Open WebUI 內執行。

```yaml
name: webui-tunnel # 專案名稱，資料夾名稱全是中文時必須自行指定

services:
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

1. 在原本的專案資料夾停止服務。**不要加上 `-v`**，以免刪除資料。

```bash
docker compose down
```

2. 確認網路存在。

```bash
docker network inspect webui-net >/dev/null 2>&1 || docker network create webui-net
```

3. 確認 Open WebUI 的資料 Volume 存在。

```bash
docker volume inspect open-webui
```

找不到時，執行 `docker volume ls` 找出原本的名稱，再修改設定檔，避免開啟空白的 Open WebUI。

4. 從專案根目錄進入範例資料夾。

```bash
cd OpenWebUI/pipeline/Pipeline_02_整合Cloudflare/範例檔
```

5. 執行 `cp .env.example .env`，再用 `nano .env` 填入 Cloudflare 權杖（Token）。
6. 啟動服務。

```bash
docker compose up -d
```

**預期結果**：開啟公開網址後，能登入並看到原有對話，也能使用改寫後的流程。Cloudflare 的服務網址維持 `http://open-webui:8080`。

[↑ 回到本章導覽](#02-停用舊服務並保留對外連線)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 舊模型仍出現在選單 | 確認已關閉 9099 的連線，再重新整理頁面 |
| 登入後沒有原本的對話 | 停止服務，檢查設定檔的 Volume 名稱 |
| `pipelines` 容器又出現 | 檢查所有 `docker-compose.yml`，移除該服務 |
| 新函式缺少套件 | 在程式開頭的 `requirements:` 加入套件名稱，再重新儲存 |

## 自我檢核

- 已有舊程式的備份，且沒有上傳到公開位置。
- `docker ps` 沒有 `pipelines`。
- 從外部網路能使用新函式。

[⬅️ 01 第一個多步驟流程](../Pipeline_01_第一個Pipeline/README.md) ｜ [🏠 回總覽](../README.md) ｜ [03 改寫維基百科流程 ➔](../Pipeline_03_程式碼實作/README.md)
