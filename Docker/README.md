[🏠 課程總覽](../README.md) › Docker 總覽

# 使用 Docker 安裝與管理服務

在同事的電腦上正常的程式，換到自己的電腦卻缺少套件或版本不同。**Docker** 會把程式與需要的環境包裝在一起，讓它在不同裝置上以相同方式執行。

本專案使用 Docker 執行 Open WebUI、MCP 工具與 Cloudflare Tunnel。完成本單元後，就能看懂這些服務的安裝指令與設定檔。

## 選擇你的起點

| 你的情況 | 從這裡開始 |
| --- | --- |
| 只想先安裝 Open WebUI | 完成第 01 章，再前往[部署教學](../Docker_compose快速部署open-webui/README.md) |
| 第一次使用 Docker | 依序完成第 01 至 04 章 |
| 想把自己的 Python 程式放到 Raspberry Pi | 第 06 章 |
| 想用設定檔管理服務 | 第 07 章 |
| 忘記指令 | [常用指令速查](./Docker常用的指令.md) |

## 先備知識與環境需求

- 使用 **64 位元** 的 Raspberry Pi OS，建議 Raspberry Pi 4 或 5，記憶體 4 GB 以上。
- 至少保留 10 GB 儲存空間。
- 能[使用 SSH 登入](../pi安裝流程說明/02_開機與SSH連線.md)並輸入[常用的 Linux 指令](../Linux指令操作說明/README.md)。

> Docker 新版本已不再支援 32 位元的 Raspberry Pi OS。請先執行 `uname -m`，確認顯示 `aarch64`。

## 章節導覽

| 章節 | 完成後會看到 |
| --- | --- |
| [01 安裝 Docker](./raspberry安裝docker.md) | 測試容器顯示 `Hello from Docker!` |
| [02 容器化基礎](./Docker容器化基礎與n8n部署準備.md) | 在瀏覽器開啟第一個容器中的網頁 |
| [03 docker run 常用參數](./Docker_Run.md) | 兩個容器能用名稱互相連線 |
| [04 用 Volume 保存資料](./DockerVolume.md) | 刪除容器後，資料仍然存在 |
| [05 使用 Docker Hub](./Docker_Hub介紹.md) | 選擇支援 Raspberry Pi 的映像檔 |
| [06 撰寫 Dockerfile](./DockerFile說明.md) | 把 Python 網頁製作成映像檔 |
| [07 使用 Docker Compose](./DockerCompose.md) | 一個指令啟動 WordPress 與資料庫 |
| [08 部署 n8n](./部署n8n.md) | 重建容器後，工作流程仍然存在 |
| [附錄：常用指令速查](./Docker常用的指令.md) | 依用途找到需要的指令 |

## 範例檔

| 資料夾 | 內容 | 使用埠號（Port） |
| --- | --- | --- |
| [`hello-flask`](./範例檔/hello-flask/Dockerfile) | 將 Python 網頁製作成映像檔（Image） | 8083 |
| [`nginx`](./範例檔/nginx/compose.yaml) | 顯示自己的網頁 | 8081 |
| [`wordpress`](./範例檔/wordpress/compose.yaml) | WordPress 與資料庫 | 8082 |
| [`n8n`](./範例檔/n8n/compose.yaml) | 工作流程自動化 | 5678 |

範例避開 Open WebUI 使用的 8080，可以同時執行。

[🏠 回課程總覽](../README.md)
