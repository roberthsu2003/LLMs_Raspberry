[課程總覽](../README.md) › [Docker 總覽](./README.md) › 08 部署 n8n

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ **08 部署 n8n**

# 08 部署 n8n

**本章導覽** ｜ [啟動 n8n](#啟動-n8n) ｜ [讀懂設定檔](#讀懂設定檔) ｜ [確認資料會保留](#確認資料會保留) ｜ [備份與更新](#備份與更新) ｜ [使用公開網址](#使用公開網址) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

每天收到表單後，人工複製資料、寄信並通知同事，容易遺漏。**n8n** 可以把這些步驟連成自動執行的工作流程（Workflow）。它需要長時間運作，很適合用 Docker 部署在 Raspberry Pi。

開始前，請先完成[第 07 章](./DockerCompose.md)。

## 啟動 n8n

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker/範例檔/n8n
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 產生加密金鑰（Key）並複製。

```bash
openssl rand -hex 32
```

4. 執行 `nano .env`，將結果貼到 `N8N_ENCRYPTION_KEY=` 後方。
5. 還沒有 HTTPS，且要從其他電腦開啟時，將 `N8N_SECURE_COOKIE` 改成 `false`。
6. 啟動服務。

```bash
docker compose up -d
```

7. 查看紀錄，確認已完成啟動。

```bash
docker compose logs --tail 20
```

8. 開啟 `http://<樹莓派IP>:5678`。
9. 建立第一個帳號，並使用高強度密碼。這個帳號會成為擁有者。

**預期結果**：登入後看到工作流程畫面。

> `N8N_SECURE_COOKIE=false` 只適合在可信任的區域網路測試。設定公開網址前，請改回 `true`。

## 讀懂設定檔

```yaml
name: n8n

services:
  n8n:
    image: docker.n8n.io/n8nio/n8n:stable
    container_name: n8n
    restart: unless-stopped
    ports:
      - "5678:5678"
    environment:
      TZ: Asia/Taipei
      GENERIC_TIMEZONE: Asia/Taipei # 排程使用的時區
      N8N_ENCRYPTION_KEY: ${N8N_ENCRYPTION_KEY:?請先在 .env 設定加密金鑰}
      N8N_SECURE_COOKIE: ${N8N_SECURE_COOKIE:-true} # 只有 HTTPS 才傳送登入資料
    volumes:
      - n8n_data:/home/node/.n8n # 帳號、工作流程與加密後的憑證

volumes:
  n8n_data:
    name: n8n_data
```

| 設定 | 用途 |
| --- | --- |
| `n8n:stable` | 使用穩定版本 |
| `GENERIC_TIMEZONE` | 排程使用台北時間 |
| `N8N_ENCRYPTION_KEY` | 加密儲存在 n8n 的密碼與金鑰 |
| `N8N_SECURE_COOKIE` | 為 `true` 時，只在 HTTPS 傳送登入資料 |
| `n8n_data` | 重建容器（Container）後仍保留資料 |

> **請另外保存加密金鑰。** 遺失後，即使有備份也無法讀取儲存在 n8n 的密碼與金鑰。

舊教材使用 `N8N_BASIC_AUTH_USER` 與 `N8N_BASIC_AUTH_PASSWORD` 設定登入。新版已不使用，**只設定它們無法保護服務**，請改用第一次開啟時建立的帳號。

## 確認資料會保留

1. 在 n8n 建立名為「測試」的工作流程並儲存。
2. 移除容器。

```bash
docker compose down
```

3. 重新啟動。

```bash
docker compose up -d
```

**預期結果**：重新登入後，仍能看到「測試」。

## 備份與更新

1. 停止 n8n。

```bash
docker compose stop
```

2. 備份資料卷（Volume）。

```bash
docker run --rm -v n8n_data:/data:ro -v "$PWD":/backup alpine \
  tar czf /backup/n8n-backup.tar.gz -C /data .
```

3. 下載新版映像檔（Image）。

```bash
docker compose pull
```

4. 使用新版啟動。

```bash
docker compose up -d
```

**預期結果**：登入後，原本的工作流程與帳號仍可使用。跨越主要版本前，請先閱讀 [n8n 的更新說明](https://docs.n8n.io/release-notes/)。

> 備份檔含有帳號與加密後的密碼，不可上傳到 GitHub。

<details>
<summary>已經在使用 n8n，想改用這份設定</summary>

n8n 第一次啟動時，會自動產生加密金鑰並存放在資料卷。新的 `N8N_ENCRYPTION_KEY` 必須與它相同，否則 n8n 無法啟動。

1. 在舊環境查看原本的金鑰。將 `n8n` 換成舊容器名稱。

```bash
docker exec n8n cat /home/node/.n8n/config
```

2. 將 `encryptionKey` 的內容填入 `.env`。
3. 用 `docker volume ls` 確認舊資料卷名稱，並修改 `compose.yaml` 中的 `name: n8n_data`。

</details>

## 使用公開網址

外部服務需要通知 n8n 時，必須使用公開的 HTTPS 網址。

1. 在 `compose.yaml` 的 `environment` 加入自己的網址。

```yaml
      WEBHOOK_URL: https://n8n.example.com/
      N8N_PROXY_HOPS: 1
```

2. 在 `.env` 將 `N8N_SECURE_COOKIE` 改成 `true`。
3. 執行 `docker compose up -d`。
4. 依照 [Cloudflare Tunnel 教學](../tunnel/cloudflare_tunnel.md#步驟三設定公開網址)，將 Service URL 設為 `http://localhost:5678`。

**預期結果**：用公開網址登入後，Webhook 節點顯示的 Production URL 以 `https://n8n.example.com/` 開頭。

[↑ 回到本章導覽](#08-部署-n8n)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 畫面顯示 `secure cookie` 的提醒 | 在區域網路測試時，將 `N8N_SECURE_COOKIE` 設為 `false`，再執行 `docker compose up -d` |
| `Mismatching encryption keys` | `.env` 的金鑰與資料卷中的不同，請改回原本的金鑰 |
| 排程時間相差 8 小時 | 檢查 `GENERIC_TIMEZONE`，並確認工作流程的時區設定 |
| `port is already allocated` | 將 `ports` 左邊的 5678 換成其他數字 |
| 容器不斷重新啟動 | 執行 `docker compose logs --tail 50` 查看原因 |

## 自我檢核

- 重建容器後，工作流程仍然存在。
- 加密金鑰已存放在 Raspberry Pi 以外的安全位置。
- 能說明什麼情況要將 `N8N_SECURE_COOKIE` 設為 `true`。

[⬅️ 07 使用 Docker Compose](./DockerCompose.md) ｜ [🏠 回總覽](./README.md)
