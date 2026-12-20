[課程總覽](../README.md) › [Docker 總覽](./README.md) › 05 使用 Docker Hub

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ **05 使用 Docker Hub** ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 05 使用 Docker Hub

**本章導覽** ｜ [看懂映像檔名稱](#看懂映像檔名稱) ｜ [選擇可信任的映像檔](#選擇可信任的映像檔) ｜ [執行官方映像檔](#執行官方映像檔) ｜ [上傳自己的映像檔](#上傳自己的映像檔) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

需要資料庫或網頁伺服器（Server）時，不必從頭安裝。**Docker Hub** 提供已包裝好的映像檔（Image），也能存放自己製作的映像檔，方便在另一台 Raspberry Pi 使用。

## 看懂映像檔名稱

| 名稱 | 發布者 | 倉庫（Repository） | 標籤（Tag） |
| --- | --- | --- | --- |
| `nginx:alpine` | Docker 官方映像檔 | `nginx` | `alpine` |
| `n8nio/n8n:stable` | `n8nio` | `n8n` | `stable` |
| `ghcr.io/open-webui/open-webui:main` | `open-webui`，存放在 GitHub | `open-webui` | `main` |

標籤代表版本。省略標籤時會使用 `latest`，它只是預設名稱，內容可能隨時改變。長期使用的服務，建議寫出版本，例如 `postgres:17`。

| 常見文字 | 意思 |
| --- | --- |
| `slim` | 移除不常用的檔案，大小較小 |
| `alpine` | 使用精簡的 Alpine Linux，通常最小，但部分 Python 套件較難安裝 |
| `17`、`3.13` | 軟體版本 |

## 選擇可信任的映像檔

1. 在 [Docker Hub](https://hub.docker.com/) 搜尋 `httpd`。
2. 確認名稱旁有 **Docker Official Image** 或 **Verified Publisher**。
3. 開啟 **Tags**，確認要使用的版本支援 `linux/arm64`。
4. 查看最近更新日期，避免使用長期沒有維護的版本。

也能在終端機搜尋官方映像檔。

```bash
docker search --filter is-official=true httpd
```

> 任何人都能在 Docker Hub 發布映像檔。不要執行來源不明，或要求掛載 `/var/run/docker.sock` 的映像檔，這項權限可以控制整台 Raspberry Pi。

## 執行官方映像檔

1. 下載映像檔。

```bash
docker pull httpd:alpine
```

2. 確認適用架構。

```bash
docker image inspect httpd:alpine --format '{{.Architecture}}'
```

**預期結果**：在 64 位元的 Raspberry Pi 顯示 `arm64`。

3. 啟動容器（Container）。

```bash
docker run -d --name my-apache -p 8084:80 httpd:alpine
```

4. 開啟 `http://<樹莓派IP>:8084`。

**預期結果**：顯示 `It works!`。

5. 完成後刪除容器。

```bash
docker rm -f my-apache
```

## 上傳自己的映像檔

開始前，請先完成[第 06 章](./DockerFile說明.md)，建立 `hello-flask:1.0`，並在 Docker Hub 註冊帳號。

1. 登入 Docker Hub，依終端機顯示的網址與代碼完成驗證。

```bash
docker login
```

2. 加上自己的帳號名稱。將 `你的帳號` 換成 Docker ID。

```bash
docker tag hello-flask:1.0 你的帳號/hello-flask:1.0
```

3. 上傳映像檔。

```bash
docker push 你的帳號/hello-flask:1.0
```

4. 在 Docker Hub 開啟自己的倉庫。

**預期結果**：看到 `hello-flask` 與標籤 `1.0`。

5. 在公用電腦操作時，完成後登出。

```bash
docker logout
```

> 新建立的倉庫可能是公開的。上傳前，確認映像檔沒有包含 `.env`、金鑰（Key）或客戶資料。刪除後仍可能已有人下載。

在 Raspberry Pi 製作的映像檔只支援 ARM64，不能直接在一般 Windows 電腦或雲端主機使用。

<details>
<summary>製作同時支援 ARM64 與一般電腦的映像檔</summary>

在電腦的 Docker Desktop 執行下列指令，會製作兩種架構並直接上傳。

```bash
docker buildx build --platform linux/amd64,linux/arm64 \
  -t 你的帳號/hello-flask:1.0 --push .
```

</details>

[↑ 回到本章導覽](#05-使用-docker-hub)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `no matching manifest for linux/arm64` | 這個版本不支援 Raspberry Pi，請選擇其他標籤 |
| `pull access denied` | 檢查名稱是否正確，私人倉庫要先登入 |
| `denied: requested access to the resource is denied` | 標籤前方必須是自己的 Docker ID，並確認已登入 |
| `toomanyrequests` | 未登入時每 6 小時可下載 100 次，登入免費帳號後為 200 次 |

## 自我檢核

- 能從名稱分辨發布者、倉庫與標籤。
- 能確認映像檔是否支援 Raspberry Pi。
- 能說明為什麼長期使用的服務不建議使用 `latest`。

[⬅️ 04 用 Volume 保存資料](./DockerVolume.md) ｜ [🏠 回總覽](./README.md) ｜ [06 撰寫 Dockerfile ➔](./DockerFile說明.md)
