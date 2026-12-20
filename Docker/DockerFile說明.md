[課程總覽](../README.md) › [Docker 總覽](./README.md) › 06 撰寫 Dockerfile

**學習進度** ｜ [01 安裝 Docker](./raspberry安裝docker.md) ｜ [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) ｜ [03 docker run 常用參數](./Docker_Run.md) ｜ [04 用 Volume 保存資料](./DockerVolume.md) ｜ [05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ **06 撰寫 Dockerfile** ｜ [07 使用 Docker Compose](./DockerCompose.md) ｜ [08 部署 n8n](./部署n8n.md)

# 06 撰寫 Dockerfile

**本章導覽** ｜ [製作第一個映像檔](#製作第一個映像檔) ｜ [讀懂 Dockerfile](#讀懂-dockerfile) ｜ [自己改改看](#自己改改看) ｜ [製作前的檢查](#製作前的檢查) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

寫好的 Python 網頁要交給同事使用時，對方可能沒有相同版本與套件。**Dockerfile** 把準備環境的步驟寫成文字，Docker 會依照內容製作映像檔（Image），讓每個人得到相同結果。

![Dockerfile 經過 docker build 製作成映像檔，再用 docker run 建立容器](./images/build-flow.svg)

## 製作第一個映像檔

範例是一個顯示店家公告的 Flask 網頁，檔案位於 `Docker/範例檔/hello-flask`。

| 檔案 | 用途 |
| --- | --- |
| [`app.py`](./範例檔/hello-flask/app.py) | 網頁程式 |
| [`requirements.txt`](./範例檔/hello-flask/requirements.txt) | 需要安裝的 Python 套件 |
| [`Dockerfile`](./範例檔/hello-flask/Dockerfile) | 製作映像檔的步驟 |
| [`.dockerignore`](./範例檔/hello-flask/.dockerignore) | 不要放進映像檔的檔案 |

1. 從專案根目錄進入資料夾。

```bash
cd Docker/範例檔/hello-flask
```

2. 製作映像檔。最後的 `.` 代表目前的資料夾，不可省略。

```bash
docker build -t hello-flask:1.0 .
```

3. 啟動容器（Container），並用環境變數（Environment Variable）設定店名。

```bash
docker run -d --name hello-flask -p 8083:5000 -e SHOP_NAME=小明咖啡 hello-flask:1.0
```

4. 開啟 `http://<樹莓派IP>:8083`。

**預期結果**：顯示「歡迎光臨小明咖啡」。

## 讀懂 Dockerfile

```dockerfile
# 使用已安裝 Python 的精簡映像檔
FROM python:3.13-slim

# 設定工作資料夾
WORKDIR /app

# 先安裝套件，修改程式時不必重新下載
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 複製程式
COPY app.py .

# 改用一般使用者執行，降低風險
RUN useradd --create-home appuser
USER appuser

# 說明程式使用的埠號
EXPOSE 5000

# 容器啟動時執行的指令
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

| 指令 | 用途 | 執行時間 |
| --- | --- | --- |
| `FROM` | 選擇原本的映像檔 | 製作時 |
| `WORKDIR` | 設定工作資料夾，不存在時會自動建立 | 製作時 |
| `COPY` | 將主機的檔案複製到映像檔 | 製作時 |
| `RUN` | 執行安裝等指令 | 製作時 |
| `USER` | 設定執行程式的帳號 | 製作與啟動時 |
| `EXPOSE` | 記錄使用的埠號（Port），**不會** 自動開放 | 只供參考 |
| `CMD` | 啟動容器時執行的程式 | 啟動時 |

`RUN` 與 `CMD` 最容易混淆。`RUN` 在製作映像檔時安裝套件，`CMD` 則在每次啟動容器時執行程式。

### 為什麼先複製 requirements.txt

Docker 會保留每個步驟的結果。前面的內容沒有改變時，可以直接使用上次的結果。先安裝套件、最後複製程式，修改 `app.py` 後就不必重新下載套件。

### 程式為什麼使用 0.0.0.0

`0.0.0.0` 表示接受容器外的連線。使用 `127.0.0.1` 時，只有容器自己能開啟網頁，設定 `-p` 也無法從瀏覽器連線。

## 自己改改看

加入營業時間的設定。

1. 在 `app.py` 的 `shop_name` 下方加入一行。

```python
close_time = os.getenv("CLOSE_TIME", "晚上八點")
```

2. 將 `今天營業到晚上八點。` 改成 `今天營業到{close_time}。`
3. 製作新版本。

```bash
docker build -t hello-flask:1.1 .
```

4. 刪除舊容器，使用新版本啟動。

```bash
docker rm -f hello-flask
docker run -d --name hello-flask -p 8083:5000 -e CLOSE_TIME=晚上十點 hello-flask:1.1
```

**預期結果**：顯示「今天營業到晚上十點。」，而且製作時安裝套件的步驟顯示 `CACHED`。

5. 完成後執行 `docker rm -f hello-flask`。

## 製作前的檢查

- 使用 `.dockerignore` 排除 `.env`、`.git` 與虛擬環境。
- 不在 Dockerfile 寫入密碼或金鑰（Key）。它們會留在映像檔中，之後刪除也能找回。
- 寫出映像檔版本，例如 `python:3.13-slim`。
- 使用一般帳號執行程式。

<details>
<summary>縮小前端網站的映像檔：多階段製作</summary>

React 等前端專案只在製作時需要 Node.js，完成後只要提供網頁檔案。**多階段製作（Multi-stage Build）** 可以只保留最後需要的內容。

下列範例適用於 Vite 專案。

```dockerfile
# 第一階段：使用 Node.js 產生網頁
FROM node:24-alpine AS build
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

# 第二階段：只保留網頁與 nginx
FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
```

前端專案的製作方式，請看[前端開發環境](../前端開發環境配置/README.md)。

</details>

<details>
<summary>CMD 與 ENTRYPOINT 的差別</summary>

`docker run 映像檔 其他指令` 會取代 `CMD`，但會成為 `ENTRYPOINT` 的參數。

```dockerfile
ENTRYPOINT ["ping", "-c", "3"]
CMD ["localhost"]
```

直接執行會測試 `localhost`，在後方加上 `example.com` 則改為測試該網站。一般網頁服務使用 `CMD` 即可。

</details>

[↑ 回到本章導覽](#06-撰寫-dockerfile)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `failed to read dockerfile` | 確認目前位置有 `Dockerfile`，檔名沒有副檔名 |
| `COPY failed` 或 `not found` | 檔案必須在執行指令的資料夾內，也不能被 `.dockerignore` 排除 |
| 瀏覽器無法開啟 | 確認 `-p` 右邊是 5000，程式使用 `0.0.0.0` |
| 修改程式後沒有變化 | 重新製作映像檔，並刪除舊容器再啟動 |
| 容器立即結束 | 執行 `docker logs hello-flask` 查看 Python 錯誤 |

## 自我檢核

- 能製作 `hello-flask:1.0` 並從瀏覽器開啟。
- 能說明 `RUN` 與 `CMD` 的差別。
- 能用環境變數修改網頁文字，不必改程式。

[⬅️ 05 使用 Docker Hub](./Docker_Hub介紹.md) ｜ [🏠 回總覽](./README.md) ｜ [07 使用 Docker Compose ➔](./DockerCompose.md)
