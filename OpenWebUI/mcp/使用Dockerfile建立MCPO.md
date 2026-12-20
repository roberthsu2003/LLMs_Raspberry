[課程總覽](../../README.md) › [MCP 總覽](./README.md) › 入門 02 製作 mcpo 映像檔

**學習進度** ｜ [入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) ｜ **入門 02 製作 mcpo 映像檔** ｜ [入門 03 用 Docker Compose 管理 mcpo](./使用docker_compose整合Dockerfile.md) ｜ [入門 04 整合 Open WebUI 與 Cloudflare Tunnel](./整合使用open-webui和cloudflare_tunnel.md) ｜ [入門 05 同時使用多個工具](./同時安裝多個MCP_Server.md)

# 入門 02 製作 mcpo 映像檔

**本章導覽** ｜ [撰寫 Dockerfile](#撰寫-dockerfile) ｜ [製作映像檔](#製作映像檔) ｜ [啟動容器](#啟動容器) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

上一章用一長串 `docker run` 指令啟動工具，每次建立容器（Container）都要重新安裝套件，同事也很難照著重做。本章把安裝步驟寫進 **Dockerfile**，製作可以重複使用的 **映像檔（Image）**。

![Dockerfile 經 docker build 製成映像檔，再用 docker run 建立容器](./images/docker-build.svg)

| 比較 | 直接使用 `docker run` 安裝 | 使用 Dockerfile |
| --- | --- | --- |
| 安裝套件 | 每次建立容器都要下載 | 只在製作映像檔時下載 |
| 保存步驟 | 指令容易遺失 | 檔案可納入版本控制 |
| 分享給同事 | 要複製整段指令 | 提供一個檔案即可 |

第一次接觸 Dockerfile，可先閱讀[Dockerfile 使用方法說明](../../Docker/DockerFile說明.md)。

## 撰寫 Dockerfile

1. 建立專案資料夾並進入。

```bash
mkdir -p ~/mcpo-server
cd ~/mcpo-server
```

2. 開啟新檔案。

```bash
nano Dockerfile
```

3. 貼上下列內容。

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# "mcp<2" 限制版本，避免裝到 mcpo 尚未支援的新版
RUN pip install --no-cache-dir "mcp<2" mcpo mcp-server-time

EXPOSE 8000

CMD ["mcpo", "--port", "8000", "--", "mcp-server-time", "--local-timezone=Asia/Taipei"]
```

4. 按 `Ctrl + O` 與 `Enter` 儲存，再按 `Ctrl + X` 離開。

### 讀懂 Dockerfile

| 指令 | 用途 | 何時需要修改 |
| --- | --- | --- |
| `FROM` | 選擇已安裝 Python 的基礎映像檔。`slim` 版本體積較小 | 通常不改 |
| `WORKDIR` | 設定容器內的工作資料夾 | 通常不改 |
| `RUN` | 製作映像檔時安裝套件 | 加入其他 MCP 工具時 |
| `EXPOSE` | 標示服務使用的埠號（Port），不會自動對外開放 | 更換容器埠號時 |
| `CMD` | 容器啟動時執行的指令 | 更換工具或時區時 |

## 製作映像檔

```bash
docker build -t mcpo-server .
```

`-t` 指定映像檔名稱，最後的 `.` 表示 Dockerfile 在目前的資料夾。

**預期結果**：執行 `docker image ls mcpo-server` 能看到剛製作的映像檔。

## 啟動容器

1. 移除上一章的容器。

```bash
docker rm -f mcpo
```

2. 用新的映像檔建立容器。

```bash
docker run -d \
  --name mcpo \
  --network webui-net \
  -p 8000:8000 \
  mcpo-server
```

3. 查看容器狀態。

```bash
docker ps --filter name=mcpo
```

4. 在瀏覽器開啟 `http://<樹莓派IP>:8000/docs`。

**預期結果**：狀態為 `Up`，頁面列出 `/get_current_time` 與 `/convert_time`。容器名稱沒有改變，Open WebUI 的連線設定可直接沿用。

## 自己改改看

將 `--local-timezone` 改成 `Asia/Tokyo`，重新製作映像檔並建立容器。在 `/docs` 展開 `/get_current_time`，`timezone` 的說明文字應出現 `Asia/Tokyo`。確認後再改回台北。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `failed to read dockerfile` | 用 `ls` 確認檔名是 `Dockerfile`，沒有 `.txt` |
| `network webui-net not found` | 依照[上一章的準備步驟](./open-webui如何使用MCP.md#開始前的準備)建立網路 |
| 容器啟動後隨即停止 | 執行 `docker logs mcpo` 查看錯誤訊息 |
| 修改 Dockerfile 後沒有變化 | 重新執行 `docker build`，再刪除並建立容器 |

## 自我檢核

- 能用自己製作的映像檔啟動時間工具。
- 能說明 `RUN` 與 `CMD` 分別在什麼時候執行。

[⬅️ 入門 01 讓模型查詢時間](./open-webui如何使用MCP.md) ｜ [🏠 回總覽](./README.md) ｜ [入門 03 用 Docker Compose 管理 mcpo ➔](./使用docker_compose整合Dockerfile.md)
