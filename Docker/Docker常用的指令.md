[課程總覽](../README.md) › [Docker 總覽](./README.md) › 常用指令速查

# Docker 常用指令速查

忘記指令時，依照想做的事查詢。將 `my-web`、`nginx:alpine` 等名稱換成自己的內容。

**本章導覽** ｜ [容器](#容器) ｜ [映像檔](#映像檔) ｜ [Compose](#compose) ｜ [資料卷與網路](#資料卷與網路) ｜ [檢查問題](#檢查問題) ｜ [清理空間](#清理空間)

## 容器

| 想做的事 | 指令 |
| --- | --- |
| 建立並啟動容器（Container） | `docker run -d --name my-web -p 8081:80 nginx:alpine` |
| 查看執行中的容器 | `docker ps` |
| 查看全部容器，包含已停止 | `docker ps -a` |
| 停止、啟動、重新啟動 | `docker stop my-web`、`docker start my-web`、`docker restart my-web` |
| 刪除已停止的容器 | `docker rm my-web` |
| 停止並刪除 | `docker rm -f my-web` |
| 進入容器 | `docker exec -it my-web sh` |
| 從容器複製檔案 | `docker cp my-web:/etc/nginx/nginx.conf .` |

參數說明請看[第 03 章](./Docker_Run.md)。

## 映像檔

| 想做的事 | 指令 |
| --- | --- |
| 下載映像檔（Image） | `docker pull nginx:alpine` |
| 列出映像檔 | `docker images` |
| 製作映像檔 | `docker build -t my-app:1.0 .` |
| 不使用先前結果，重新製作 | `docker build --no-cache -t my-app:1.0 .` |
| 加上另一個名稱 | `docker tag my-app:1.0 你的帳號/my-app:1.0` |
| 上傳到 Docker Hub | `docker push 你的帳號/my-app:1.0` |
| 刪除映像檔 | `docker rmi nginx:alpine` |

## Compose

在 `compose.yaml` 所在的資料夾執行。

| 想做的事 | 指令 |
| --- | --- |
| 啟動或套用新設定 | `docker compose up -d` |
| 重新製作並啟動 | `docker compose up -d --build` |
| 查看狀態 | `docker compose ps` |
| 查看紀錄 | `docker compose logs -f` |
| 更新映像檔 | `docker compose pull`，再執行 `docker compose up -d` |
| 停止並移除，保留資料 | `docker compose down` |

> `docker compose down -v` 會一併刪除設定檔建立的資料卷，資料無法復原。

## 資料卷與網路

| 想做的事 | 指令 |
| --- | --- |
| 列出資料卷（Volume） | `docker volume ls` |
| 建立資料卷 | `docker volume create my-data` |
| 查看資料卷位置 | `docker volume inspect my-data` |
| 刪除資料卷與其中的資料 | `docker volume rm my-data` |
| 列出網路 | `docker network ls` |
| 建立網路 | `docker network create my-network` |
| 查看網路中的容器 | `docker network inspect my-network` |

## 檢查問題

服務無法使用時，依序檢查。

1. 確認容器是否正在執行。

```bash
docker ps -a
```

2. 查看最後 50 行紀錄。

```bash
docker logs --tail 50 my-web
```

3. 查看 CPU 與記憶體（RAM）用量。

```bash
docker stats --no-stream
```

4. 查看埠號（Port）設定。

```bash
docker port my-web
```

| `STATUS` | 意思 |
| --- | --- |
| `Up` | 正在執行 |
| `Up (healthy)` | 正在執行，並已通過檢查 |
| `Restarting` | 不斷重新啟動，請查看紀錄 |
| `Exited (0)` | 工作正常結束 |
| `Exited` 後方是其他數字 | 發生錯誤，請查看紀錄 |

## 清理空間

1. 查看目前用量。

```bash
docker system df
```

2. 先執行影響最小的清理，刪除沒有名稱的舊映像檔。

```bash
docker image prune
```

3. 空間仍不足時，刪除製作映像檔的暫存資料。

```bash
docker builder prune
```

**預期結果**：最後一行顯示釋放的空間。

執行下列指令前，請先確認影響。

| 指令 | 會刪除的內容 |
| --- | --- |
| `docker image prune -a` | 所有沒有被容器使用的映像檔，需要時要重新下載 |
| `docker system prune` | 已停止的容器、未使用的網路、沒有名稱的映像檔與暫存資料 |
| `docker system prune -a` | 上述內容，以及所有沒有被容器使用的映像檔 |
| `docker volume prune` | 未使用的 **匿名** 資料卷 |
| `docker volume prune -a` | **所有** 未使用的資料卷，包含自己命名的資料，無法復原 |

> 不要排程自動執行 `docker system prune -af`。暫時停止的服務會被刪除，之後也必須重新下載映像檔。

[🏠 回總覽](./README.md)
