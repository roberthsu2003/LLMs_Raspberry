[課程總覽](../README.md) › [Docker 總覽](./README.md) › 07 使用 Docker Compose

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [06 撰寫 Dockerfile](./DockerFile說明.md) ｜ **07 使用 Docker Compose** ｜ [08 部署 n8n](./部署n8n.md)

# 07 使用 Docker Compose

**本章導覽** ｜ [從 docker run 改成設定檔](#從-docker-run-改成設定檔) ｜ [同時啟動兩項服務](#同時啟動兩項服務) ｜ [常用指令](#常用指令) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

一個服務可能需要設定埠號（Port）、資料位置與密碼。每次都輸入長指令，容易遺漏內容。**Docker Compose** 把設定寫在 `compose.yaml`，用一個指令啟動全部服務。

使用第 01 章的方式安裝 Docker 時，已經包含 Compose。新版指令是 `docker compose`，中間使用空白。舊版 `docker-compose` 已停止維護。

## 從 docker run 改成設定檔

下列指令可以改寫成設定檔。

```bash
docker run -d --restart unless-stopped -p 8081:80 \
  -v "$PWD/html":/usr/share/nginx/html:ro nginx:alpine
```

```yaml
name: my-website

services:
  web:
    image: nginx:alpine
    restart: unless-stopped
    ports:
      - "8081:80"
    volumes:
      - ./html:/usr/share/nginx/html:ro # ro 表示容器只能讀取
```

| `docker run` | `compose.yaml` |
| --- | --- |
| `nginx:alpine` | `image` |
| `-p 8081:80` | `ports` |
| `-v` | `volumes` |
| `-e` | `environment` |
| `--restart` | `restart` |
| `-d` | 啟動時使用 `docker compose up -d` |

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker/範例檔/nginx
```

2. 啟動服務。

```bash
docker compose up -d
```

3. 開啟 `http://<樹莓派IP>:8081`。

**預期結果**：顯示「這是從 Raspberry Pi 提供的網頁」。

4. 停止並移除。

```bash
docker compose down
```

### 撰寫 YAML 的規則

- 使用 **空格** 縮排，不可使用 Tab。同一層的內容要對齊。
- 冒號後方要有一個空格。
- 以 `-` 開頭的是清單。
- 埠號加上引號，例如 `"8081:80"`。

不需要寫 `version:`，新版 Compose 會忽略並顯示警告。

## 同時啟動兩項服務

WordPress 需要網頁程式與資料庫。下列設定會一起啟動，並等資料庫準備好才啟動 WordPress。

![瀏覽器連到 WordPress 容器，WordPress 再用服務名稱 db 連到資料庫](./images/wordpress.svg)

```yaml
name: wordpress

services:
  db:
    image: mariadb:11.8
    restart: unless-stopped
    environment:
      MARIADB_DATABASE: wordpress
      MARIADB_USER: wordpress
      MARIADB_PASSWORD: ${DB_PASSWORD:?請先在 .env 設定資料庫密碼}
      MARIADB_RANDOM_ROOT_PASSWORD: "1"
    volumes:
      - db_data:/var/lib/mysql
    healthcheck: # 確認資料庫已能接受連線
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 10s
      timeout: 5s
      retries: 10
      start_period: 30s

  wordpress:
    image: wordpress:latest
    restart: unless-stopped
    depends_on:
      db:
        condition: service_healthy # 等資料庫準備好才啟動
    ports:
      - "8082:80"
    environment:
      WORDPRESS_DB_HOST: db # 使用服務名稱連線
      WORDPRESS_DB_NAME: wordpress
      WORDPRESS_DB_USER: wordpress
      WORDPRESS_DB_PASSWORD: ${DB_PASSWORD}
    volumes:
      - wp_data:/var/www/html

volumes:
  db_data:
  wp_data:
```

### 啟動 WordPress

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker/範例檔/wordpress
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 產生密碼並複製。

```bash
openssl rand -hex 16
```

4. 執行 `nano .env`，將密碼貼到 `DB_PASSWORD=` 後方。
5. 啟動服務。

```bash
docker compose up -d
```

6. 查看狀態，等待 `db` 顯示 `healthy`。

```bash
docker compose ps
```

7. 開啟 `http://<樹莓派IP>:8082`，依畫面建立網站。

**預期結果**：能登入 WordPress 並新增文章。執行 `docker compose down` 再重新啟動後，文章仍然存在。

### 讀懂重要設定

| 設定 | 用途 |
| --- | --- |
| `WORDPRESS_DB_HOST: db` | 用服務名稱連到資料庫，不需要知道 IP |
| `${DB_PASSWORD}` | 從 `.env` 讀取密碼 |
| `healthcheck` | 定期確認資料庫能使用 |
| `depends_on` 與 `service_healthy` | 等資料庫準備好才啟動 WordPress |
| 最下方的 `volumes` | 宣告用來保存資料的資料卷（Volume） |

資料庫沒有設定 `ports`，因此只有 WordPress 能連線，其他裝置無法直接使用。

## 常用指令

下列指令都要在 `compose.yaml` 所在的資料夾執行。

| 想做的事 | 指令 |
| --- | --- |
| 啟動，或套用修改後的設定 | `docker compose up -d` |
| 查看狀態 | `docker compose ps` |
| 持續查看紀錄 | `docker compose logs -f` |
| 在服務中執行指令 | `docker compose exec 服務名稱 sh` |
| 檢查設定檔 | `docker compose config` |
| 下載新版映像檔（Image） | `docker compose pull` |
| 停止並移除容器（Container） | `docker compose down` |

> `docker compose down -v` 會 **一併刪除資料**。只想停止服務時，不要加上 `-v`。`docker compose config` 會顯示 `.env` 的密碼，不要將結果貼給他人。

## 自己改改看

將 WordPress 改用 8085。

1. 修改 `ports` 左邊的數字。
2. 執行 `docker compose up -d`。

**預期結果**：只有 WordPress 重新建立，資料庫繼續執行。已完成安裝的 WordPress 會記住原本的網址，因此請在首次設定前修改。

[↑ 回到本章導覽](#07-使用-docker-compose)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `no configuration file provided` | 切換到 `compose.yaml` 所在的資料夾 |
| `yaml: line ...` | 檢查該行附近的縮排與冒號 |
| `請先在 .env 設定資料庫密碼` | 建立 `.env` 並填入密碼 |
| `Error establishing a database connection` | 用 `docker compose logs db` 查看原因。若啟動後才修改密碼，資料庫仍會使用第一次設定的密碼 |
| `project name must not be empty` | 資料夾名稱全是中文時，在最上方加入 `name: 英文名稱` |

## 自我檢核

- 能將簡單的 `docker run` 指令改寫成 `compose.yaml`。
- 能說明 WordPress 為什麼可以使用 `db` 連到資料庫。
- 能說明 `down` 與 `down -v` 的差別。

[⬅️ 06 撰寫 Dockerfile](./DockerFile說明.md) ｜ [🏠 回總覽](./README.md) ｜ [08 部署 n8n ➔](./部署n8n.md)
