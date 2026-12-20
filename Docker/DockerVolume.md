[課程總覽](../README.md) › [Docker 總覽](./README.md) › 04 用 Volume 保存資料

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ **04 用 Volume 保存資料** ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 04 用 Volume 保存資料

**本章導覽** ｜ [選擇保存方式](#選擇保存方式) ｜ [確認資料會保留](#確認資料會保留) ｜ [使用自己的網頁](#使用自己的網頁) ｜ [備份與還原](#備份與還原) ｜ [管理資料卷](#管理資料卷) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

更新 Open WebUI 時，通常要刪除舊容器（Container），再用新版映像檔（Image）建立。帳號與對話如果放在容器內，就會一起消失。**資料卷（Volume）** 把資料存放在容器外，讓更新與重建不影響資料。

![刪除舊容器後，新容器連接相同的資料卷，仍能讀取原本的資料](./images/volume-flow.svg)

## 選擇保存方式

| 方式 | 寫法 | 適合用途 |
| --- | --- | --- |
| **資料卷（Volume）** | `-v my-data:/data` | 資料庫、帳號與對話，由 Docker 管理位置 |
| **綁定掛載（Bind Mount）** | `-v "$PWD/html":/data` | 自己要編輯的網頁、設定檔與程式 |
| **暫存（tmpfs）** | `--tmpfs /data` | 停止後不需要保留的資料，只存放在記憶體 |

分辨方式是看冒號左邊。只有名稱時是資料卷，以 `/`、`./` 或 `$PWD` 開頭時是綁定掛載。

## 確認資料會保留

1. 建立資料卷。

```bash
docker volume create demo-data
```

2. 在第一個容器寫入資料。結束後，容器會自動刪除。

```bash
docker run --rm -v demo-data:/data alpine sh -c 'echo "第一筆訂單" > /data/order.txt'
```

3. 在另一個新容器讀取資料。

```bash
docker run --rm -v demo-data:/data alpine cat /data/order.txt
```

**預期結果**：顯示 `第一筆訂單`。第一個容器已刪除，資料仍然存在。

## 使用自己的網頁

綁定掛載會讓容器直接使用主機的資料夾。

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker/範例檔/nginx
```

2. 啟動網頁伺服器（Server）。`:ro` 表示容器只能讀取。

```bash
docker run -d --name my-site -p 8081:80 -v "$PWD/html":/usr/share/nginx/html:ro nginx:alpine
```

3. 開啟 `http://<樹莓派IP>:8081`。
4. 執行 `nano html/index.html`，修改標題並儲存。
5. 重新整理瀏覽器。

**預期結果**：不必重新啟動容器，就能看到修改後的標題。

6. 完成後刪除容器。

```bash
docker rm -f my-site
```

## 備份與還原

以下使用前面建立的 `demo-data`。備份資料庫或 Open WebUI 時，請先停止使用資料卷的容器，避免資料在備份途中改變。

1. 備份到目前的資料夾。

```bash
docker run --rm -v demo-data:/data:ro -v "$PWD":/backup alpine \
  tar czf /backup/demo-data.tar.gz -C /data .
```

2. 查看備份內容。

```bash
tar tzf demo-data.tar.gz
```

**預期結果**：清單包含 `./order.txt`。

3. 建立新的資料卷。

```bash
docker volume create demo-restore
```

4. 還原資料。

```bash
docker run --rm -v demo-restore:/data -v "$PWD":/backup:ro alpine \
  tar xzf /backup/demo-data.tar.gz -C /data
```

5. 確認還原結果。

```bash
docker run --rm -v demo-restore:/data alpine cat /data/order.txt
```

**預期結果**：顯示 `第一筆訂單`。

> 備份檔可能包含帳號、對話與金鑰（Key），不可上傳到 GitHub。

## 管理資料卷

| 想做的事 | 指令 |
| --- | --- |
| 列出所有資料卷 | `docker volume ls` |
| 查看存放位置 | `docker volume inspect demo-data` |
| 刪除指定資料卷 | `docker volume rm demo-data` |

完成練習後，刪除測試資料。

```bash
docker volume rm demo-data demo-restore
```

> 刪除資料卷後無法復原。`docker volume prune -a` 會刪除 **所有** 沒有被容器使用的資料卷，包含暫時移除容器的服務，請避免使用。

[↑ 回到本章導覽](#04-用-volume-保存資料)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 重建容器後資料不見 | 檢查資料卷名稱與容器路徑是否和原本相同 |
| `volume is in use` | 先停止並刪除使用它的容器 |
| 綁定掛載後資料夾是空的 | 確認主機路徑正確。主機的空資料夾會蓋住容器內原有的檔案 |
| `Permission denied` | 容器使用的帳號沒有資料夾權限，可先改用資料卷 |
| 備份檔無法刪除 | 備份檔由 root 建立，使用 `sudo rm demo-data.tar.gz` |

## 自我檢核

- 能從 `-v` 的寫法分辨資料卷與綁定掛載。
- 能備份資料卷並還原到另一個資料卷。
- 能說明更新服務前，為什麼要確認資料位置。

[⬅️ 03 docker run 常用參數](./Docker_Run.md) ｜ [🏠 回總覽](./README.md) ｜ [05 使用 Docker Hub ➔](./Docker_Hub介紹.md)
