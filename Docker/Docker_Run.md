[課程總覽](../README.md) › [Docker 總覽](./README.md) › 03 docker run 常用參數

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ **03 docker run 常用參數** ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 03 docker run 常用參數

**本章導覽** ｜ [看懂一個完整指令](#看懂一個完整指令) ｜ [開放埠號](#開放埠號) ｜ [設定重新啟動](#設定重新啟動) ｜ [選擇網路](#選擇網路) ｜ [執行短暫的工作](#執行短暫的工作) ｜ [限制使用資源](#限制使用資源) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

安裝教學常提供一長串 `docker run` 指令。看懂每個參數後，就能修改埠號（Port）、資料位置與重新啟動方式，不必照抄。

## 看懂一個完整指令

```bash
docker run -d \
  --name my-web \
  --restart unless-stopped \
  -p 8081:80 \
  -e TZ=Asia/Taipei \
  -v web-data:/usr/share/nginx/html \
  nginx:alpine
```

行尾的 `\` 表示指令還沒結束，後方不可有空白。映像檔（Image）名稱要放在所有參數之後。

| 參數 | 用途 | 修改時機 |
| --- | --- | --- |
| `-d` | 在背景執行 | 長時間執行的服務都要使用 |
| `--name` | 設定容器（Container）名稱 | 方便之後停止或查看紀錄 |
| `--restart` | 設定自動重新啟動 | 希望開機後自動執行 |
| `-p 主機:容器` | 開放埠號 | 主機埠號已被使用時，只改左邊 |
| `-e 名稱=值` | 設定環境變數（Environment Variable） | 修改密碼、時區等設定 |
| `-v 來源:容器路徑` | 保存資料 | 資料不可隨容器刪除 |

## 開放埠號

| 寫法 | 誰可以連線 |
| --- | --- |
| `-p 8081:80` | 同一個網路內的所有裝置 |
| `-p 127.0.0.1:8081:80` | 只有 Raspberry Pi 本機 |
| 不使用 `-p` | 只有同一個 Docker 網路內的容器 |

> Docker 開放的埠號會略過 `ufw` 防火牆規則。不想讓其他裝置連線時，請使用 `127.0.0.1` 的寫法。

## 設定重新啟動

| 設定 | 行為 |
| --- | --- |
| `no` | 不自動啟動，這是預設值 |
| `on-failure` | 發生錯誤時才重新啟動 |
| `unless-stopped` | 自動啟動，但手動停止後不再啟動，**多數服務建議使用** |
| `always` | 自動啟動。手動停止後，Docker 重新啟動時仍會再次執行 |

## 選擇網路

![主機網路直接使用 Raspberry Pi 的網路，自訂網路則讓容器用名稱互相連線](./images/networks.svg)

| 方式 | 用途 |
| --- | --- |
| 預設網路 | 單獨執行一個容器 |
| `--network my-network` | 讓多個容器使用名稱互相連線 |
| `--network host` | 直接使用 Raspberry Pi 的網路，不需要 `-p` |

### 讓兩個容器互相連線

1. 建立網路。

```bash
docker network create my-network
```

2. 啟動網頁伺服器（Server），不開放埠號。

```bash
docker run -d --name web --network my-network nginx:alpine
```

3. 從另一個容器使用名稱 `web` 連線。

```bash
docker run --rm --network my-network alpine wget -qO- http://web
```

**預期結果**：顯示 nginx 首頁的 HTML。兩個容器在同一個網路，因此能用名稱找到彼此。

4. 刪除測試資源。

```bash
docker rm -f web && docker network rm my-network
```

> 在容器內，`127.0.0.1` 指向容器自己，不是 Raspberry Pi，也不是其他容器。

## 執行短暫的工作

`--rm` 會在結束後刪除容器，`-it` 則可以輸入指令。兩者適合用來測試。

```bash
docker run --rm -it python:3.13-slim python
```

出現 `>>>` 後輸入 `print(1 + 1)`，再輸入 `exit()` 離開。

**預期結果**：顯示 `2`。不必在 Raspberry Pi 安裝這個版本的 Python，離開後也不會留下容器。

## 限制使用資源

避免單一服務用完 Raspberry Pi 的記憶體（RAM）時，可以設定上限。

```bash
docker run -d --name limited-web --memory 256m --cpus 1.5 -p 8081:80 nginx:alpine
```

執行 `docker stats --no-stream limited-web` 查看用量。

**預期結果**：`MEM USAGE / LIMIT` 的右方顯示 `256MiB`。完成後執行 `docker rm -f limited-web`。

<details>
<summary>記憶體限制沒有作用</summary>

部分 Raspberry Pi OS 預設關閉這項功能。執行 `docker info`，若出現 `No memory limit support`，再進行下列設定。

1. 備份開機設定。

```bash
sudo cp /boot/firmware/cmdline.txt /boot/firmware/cmdline.txt.bak
```

2. 執行 `sudo nano /boot/firmware/cmdline.txt`。
3. 在 **同一行** 的最後加上一個空白與下列文字，不可換行。

```text
cgroup_enable=memory
```

4. 重新開機。

```bash
sudo reboot
```

</details>

## 自己改改看

將第一個範例改成使用 8090，並設定成只有 Raspberry Pi 本機能開啟。

**預期結果**：在 Raspberry Pi 執行 `curl http://127.0.0.1:8090` 能取得網頁，從其他電腦則無法開啟。

<details>
<summary>參考答案</summary>

```bash
docker run -d --name my-web-2 -p 127.0.0.1:8090:80 nginx:alpine
```

完成後執行 `docker rm -f my-web-2`。

</details>

[↑ 回到本章導覽](#03-docker-run-常用參數)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 參數沒有作用 | 確認參數寫在映像檔名稱 **前面** |
| `invalid reference format` | 檢查行尾 `\` 後方是否有空白，或引號是否不成對 |
| 想修改已建立容器的參數 | 大多需要刪除後重新建立，資料請先放在 Volume |
| 容器啟動後立即結束 | 執行 `docker logs 容器名稱` 查看原因 |

指令越來越長時，可以改用[第 07 章](./DockerCompose.md)的設定檔管理。

## 自我檢核

- 能將服務改到不同的主機埠號。
- 能說明 `always` 與 `unless-stopped` 的差別。
- 能讓一個容器用名稱連到另一個容器。

[⬅️ 02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [🏠 回總覽](./README.md) ｜ [04 用 Volume 保存資料 ➔](./DockerVolume.md)
