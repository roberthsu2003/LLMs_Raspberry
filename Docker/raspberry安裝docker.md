[課程總覽](../README.md) › [Docker 總覽](./README.md) › 01 安裝 Docker

**學習進度** ｜ **01 安裝 Docker** ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 01 安裝 Docker

**本章導覽** ｜ [確認系統](#確認系統) ｜ [安裝 Docker](#安裝-docker) ｜ [驗證安裝](#驗證安裝) ｜ [長期使用前的設定](#長期使用前的設定) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

Raspberry Pi 可以使用 Docker 官方的安裝程式。完成後，執行一個測試容器（Container），確認下載與執行都正常。

## 確認系統

1. 確認系統是 64 位元。

```bash
uname -m
```

**預期結果**：顯示 `aarch64`。若顯示 `armv7l`，請先重新安裝 64 位元的 Raspberry Pi OS。

2. 查看剩餘空間。

```bash
df -h /
```

3. 更新系統。

```bash
sudo apt update && sudo apt full-upgrade -y
```

## 安裝 Docker

1. 下載官方安裝程式。

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
```

2. 執行安裝程式。

```bash
sudo sh get-docker.sh
```

3. 將自己的帳號加入 `docker` 群組，之後不必每次輸入 `sudo`。

```bash
sudo usermod -aG docker $USER
```

4. 執行 `exit` 中斷 SSH，再重新登入，讓設定生效。

> 加入 `docker` 群組的帳號，等同擁有系統管理員權限。多人共用時，只加入可信任的帳號。

<details>
<summary>在 macOS 或 Windows 安裝</summary>

1. 在 [Docker Desktop 下載頁](https://www.docker.com/products/docker-desktop/)下載安裝檔。
2. 依畫面完成安裝並重新啟動電腦。Windows 會使用 WSL 2，若出現安裝提示，請依說明完成。
3. 開啟 Docker Desktop，等待狀態顯示執行中。

之後在終端機或 PowerShell 使用相同的 `docker` 指令。

</details>

## 驗證安裝

1. 查看 Docker 與 Compose 版本。

```bash
docker --version
docker compose version
```

2. 執行測試容器。

```bash
docker run --rm hello-world
```

**預期結果**：出現 `Hello from Docker!`。

3. 確認 Docker 會在開機時自動啟動。

```bash
systemctl is-enabled docker
```

**預期結果**：顯示 `enabled`。

執行 `docker run` 時，Docker 依序完成下列工作。

![Docker 先檢查本機有沒有映像檔，沒有就從 Docker Hub 下載，再建立容器並執行](./images/run-flow.svg)

## 長期使用前的設定

服務會持續產生紀錄。Docker 預設不限制紀錄大小，長期執行可能用完 microSD 卡的空間。

1. 確認是否已有設定檔。

```bash
sudo cat /etc/docker/daemon.json
```

2. 顯示 `No such file or directory` 時，執行 `sudo nano /etc/docker/daemon.json`，加入下列內容。已有內容時，請將設定合併到原本的大括號內。

```json
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
```

3. 重新啟動 Docker。執行中的服務會暫時中斷。

```bash
sudo systemctl restart docker
```

**預期結果**：執行 `docker info --format '{{.LoggingDriver}}'` 顯示 `json-file`。每個 **新建立** 的容器最多保留約 30 MB 紀錄。

[↑ 回到本章導覽](#01-安裝-docker)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `permission denied ... docker.sock` | 重新登入 SSH，再執行 `groups` 確認有 `docker` |
| `Cannot connect to the Docker daemon` | 執行 `sudo systemctl start docker`，macOS 與 Windows 請開啟 Docker Desktop |
| `exec format error` | 映像檔（Image）不支援 ARM64，請在 Docker Hub 選擇支援 `linux/arm64` 的版本 |
| `no space left on device` | 執行 `docker system df` 查看用量，再依[清理空間](./Docker常用的指令.md#清理空間)處理 |
| `toomanyrequests` | 已達 Docker Hub 的下載次數上限，等待一段時間，或登入後再下載 |
| 修改 `daemon.json` 後無法啟動 | 檢查逗號與引號，並執行 `sudo journalctl -u docker -n 20 --no-pager` |

## 自我檢核

- 不加 `sudo` 也能執行 `docker run --rm hello-world`。
- 重新開機後，`docker ps` 可以正常使用。
- 能說明第一次執行時，Docker 從哪裡取得映像檔。

[🏠 回總覽](./README.md) ｜ [02 容器化基礎 ➔](./Docker容器化基礎與n8n部署準備.md)
