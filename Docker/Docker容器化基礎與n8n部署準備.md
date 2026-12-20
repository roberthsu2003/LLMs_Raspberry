[課程總覽](../README.md) › [Docker 總覽](./README.md) › 02 容器化基礎

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ **02 容器化基礎** ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 02 容器化基礎

**本章導覽** ｜ [認識映像檔、容器與主機](#認識映像檔容器與主機) ｜ [執行第一個網頁](#執行第一個網頁) ｜ [觀察容器的資料](#觀察容器的資料) ｜ [停止與移除](#停止與移除) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

安裝一個服務前，常要先準備語言版本、套件與設定。Docker 把這些內容包裝成標準格式，取得後就能執行，不需要時也能完整移除。

本章從一個網頁伺服器（Server）開始，認識五個常用名詞。這些觀念會用在 [n8n](./部署n8n.md) 與 [Open WebUI](../Docker_compose快速部署open-webui/README.md)。

## 認識映像檔、容器與主機

![映像檔像食譜，主機上的 Docker 依照同一份映像檔建立多個容器](./images/image-container.svg)

| 名詞 | 比喻 | 說明 |
| --- | --- | --- |
| **主機（Host）** | 廚房 | 執行 Docker 的 Raspberry Pi 或電腦 |
| **映像檔（Image）** | 食譜 | 程式與環境的範本，內容不會改變 |
| **容器（Container）** | 照食譜做出的菜 | 正在執行的程式，可以隨時刪除再重做 |
| **資料卷（Volume）** | 冰箱 | 刪除容器後仍會保留的資料 |
| **埠號（Port）** | 出餐口 | 從外面連到容器的入口 |

學過 Python 時，也可以把映像檔想成類別（Class），容器則是用類別建立的物件（Object）。

### 容器與虛擬機的差別

| 比較 | 容器 | 虛擬機（Virtual Machine） |
| --- | --- | --- |
| 包含的內容 | 程式與需要的套件 | 完整的作業系統 |
| 啟動速度 | 通常數秒 | 通常較久 |
| 使用空間 | 較少 | 較多 |

## 執行第一個網頁

1. 啟動 nginx 網頁伺服器。

```bash
docker run -d --name my-web -p 8081:80 nginx:alpine
```

2. 查看執行中的容器。

```bash
docker ps
```

3. 用瀏覽器開啟 `http://<樹莓派IP>:8081`。

**預期結果**：看到 `Welcome to nginx!`。

| 部分 | 意思 |
| --- | --- |
| `docker run` | 建立並啟動容器 |
| `-d` | 在背景執行，關閉終端機後仍繼續 |
| `--name my-web` | 將容器命名為 `my-web` |
| `-p 8081:80` | 將主機的 8081 連到容器的 80 |
| `nginx:alpine` | 映像檔名稱與版本 |

![瀏覽器連到 Raspberry Pi 的 8081，Docker 再轉送到容器的 80](./images/port-mapping.svg)

沒有使用 `-p` 時，容器仍會執行，但無法從瀏覽器開啟。

## 觀察容器的資料

以下實驗會修改網頁，再重新建立容器。

1. 修改容器內的首頁。

```bash
docker exec my-web sh -c 'echo "<h1>Hello Docker</h1>" > /usr/share/nginx/html/index.html'
```

2. 重新整理瀏覽器，確認顯示 `Hello Docker`。
3. 刪除容器。

```bash
docker rm -f my-web
```

4. 使用相同指令重新建立。

```bash
docker run -d --name my-web -p 8081:80 nginx:alpine
```

5. 重新整理瀏覽器。

**預期結果**：恢復成 `Welcome to nginx!`。修改的內容存放在舊容器中，刪除後也跟著消失。需要保留的資料要放在資料卷，做法請看[第 04 章](./DockerVolume.md)。

## 停止與移除

| 想做的事 | 指令 |
| --- | --- |
| 查看紀錄 | `docker logs my-web` |
| 暫停使用 | `docker stop my-web` |
| 再次啟動 | `docker start my-web` |
| 刪除容器 | `docker rm -f my-web` |

1. 執行 `docker stop my-web`。
2. 執行 `docker ps`，確認清單中沒有 `my-web`。
3. 執行 `docker ps -a`，查看包含已停止的容器。
4. 執行 `docker rm my-web`，刪除容器。

**預期結果**：再次執行 `docker ps -a` 時，已看不到 `my-web`。

[↑ 回到本章導覽](#02-容器化基礎)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `port is already allocated` | 主機的埠號已被使用，將 `8081` 換成其他數字 |
| `The container name "/my-web" is already in use` | 執行 `docker rm -f my-web`，或換一個名稱 |
| 網頁無法開啟 | 用 `docker ps` 確認容器正在執行，並檢查 `PORTS` 欄位 |
| `docker ps` 沒有顯示容器 | 執行 `docker ps -a`，再用 `docker logs 容器名稱` 查看停止原因 |

## 自我檢核

- 能用自己的話說明映像檔與容器的差別。
- 能說明 `-p 8081:80` 中兩個數字的位置。
- 能說明為什麼重新建立容器後，修改的網頁會消失。

[⬅️ 01 安裝 Docker](./raspberry安裝docker.md) ｜ [🏠 回總覽](./README.md) ｜ [03 docker run 常用參數 ➔](./Docker_Run.md)
