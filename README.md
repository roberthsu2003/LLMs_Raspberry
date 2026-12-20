# 在 Raspberry Pi 上打造本地端 AI 助理

從選購硬體開始，一步步在 **Raspberry Pi** 上安裝 **Ollama** 與 **Open WebUI**，完成一套可用瀏覽器操作的 **大型語言模型（LLM）** 服務，再依需求加上遠端連線與自訂功能。

**快速導覽** ｜ [開始之前](#開始之前) ｜ [建議學習順序](#建議學習順序) ｜ [擴充 Open WebUI](#擴充-open-webui) ｜ [遠端連線](#遠端連線) ｜ [Docker 教材](#docker-教材) ｜ [進階應用](#進階應用)

![從準備硬體到擴充功能的六個學習階段](./resources/diagrams/learning-path.svg)

## 開始之前

| 項目 | 建議規格 | 說明 |
| --- | --- | --- |
| 主機板 | Raspberry Pi 5 | 本教材以此機型為準 |
| 記憶體 | 8 GB 或 16 GB | 8 GB 適合日常學習與小型模型，想執行較大的模型請選 16 GB |
| 作業系統 | PiOS（64-bit） | 請使用最新的 64 位元映像檔 |

> 模型越大，需要的記憶體越多，回答也越慢。名稱結尾是 `-cloud` 的 Ollama 模型在雲端執行，對話內容會離開你的 Raspberry Pi。處理私人資料時，請改用已下載到本機的模型。

## 建議學習順序

第一次接觸的讀者請依序完成。每個階段確認成果後，再進入下一階段。

| 階段 | 教材 | 完成後的成果 |
| --- | --- | --- |
| 1 | [安裝 Raspberry Pi](./pi安裝流程說明/README.md) | 可開機，並能從自己的電腦連線 |
| 2 | [Linux 指令操作](./Linux指令操作說明/README.md) | 能管理檔案、權限與系統服務 |
| 3 | [安裝 Docker](./Docker/raspberry安裝docker.md) | 可以執行容器 |
| 4 | [安裝 Ollama](./ollama安裝流程說明/README.md) | 可以在終端機與模型對話 |
| 5 | 安裝 Open WebUI（下方兩種方式擇一） | 可以用瀏覽器與模型對話 |
| 6 | [Open WebUI 操作說明](./OpenWebUI/OpenWebUI操作說明.md) | 能調整語言、提示詞與常用設定 |

**安裝 Open WebUI 的兩種方式**

- [使用 `docker run`](./OpenWebUI/OpenWebUI簡易安裝流程說明.md)：一行指令啟動，適合第一次安裝。
- [使用 Docker Compose](./Docker_compose快速部署open-webui/README.md)：把設定寫成檔案，適合長期使用，或同時啟動其他服務。

> 透過 SSH 連線時中文變成亂碼，請參考[中文亂碼的解決方法](./透過ssh連線-輸入中文會有亂碼的解決方法.md)。

## 擴充 Open WebUI

完整章節順序與練習檔案，請看 [Open WebUI 總覽](./OpenWebUI/README.md)。

### 不寫程式的功能

| 教材 | 用途 |
| --- | --- |
| [模型連線與操作](./OpenWebUI/模型操作/README.md) | 連接 Ollama 並管理模型 |
| [遊樂場](./OpenWebUI/遊樂場.md) | 比較模型能力與提示詞效果 |
| [檢索增強生成（RAG）](./OpenWebUI/檢索增強生成_RAG.md) | 讓模型依據你的文件回答 |
| [跨語言的嵌入模型](./OpenWebUI/跨語言的embedding模型.md) | 用中文查詢英文文件 |
| [技能（Skills）](./OpenWebUI/技能/README.md) | 教模型依固定步驟與格式完成工作 |
| [應用範例](./OpenWebUI/OpenWebUI應用.md) | 把文件、技能與工具組合成完整應用 |

### 需要 Python 的功能

先看你想解決的問題，再選擇擴充方式。

| 想做的事 | 擴充方式 | 設定位置 |
| --- | --- | --- |
| 修改每次對話的內容、加按鈕，或新增自訂模型 | [函式（Functions）](./OpenWebUI/Functions/README.md) | 管理員控制台 → 函式 |
| 讓模型自行決定何時查資料或執行動作 | [工具（Tools）](./OpenWebUI/工具.md) | 工作區 → 工具 |
| 用標準協定連接外部工具與資料 | [模型上下文協定（MCP）](./OpenWebUI/mcp/README.md) | 設定 → 外掛功能 |
| 把多個步驟串成固定流程，或搬移舊版 Pipelines | [流程設計（Pipeline）](./OpenWebUI/pipeline/README.md) | 管理員控制台 → 函式 |

> 不同版本的選單名稱可能略有差異，請以畫面顯示為準。

## 遠端連線

可依用途選擇連線方式，完整說明請看[遠端連線總覽](./tunnel/README.md)。

| 方式 | 適合情境 | 特點 |
| --- | --- | --- |
| [區域網路](./tunnel/local_network.md) | 在家中或教室內連線 | 不需對外公開 |
| [SSH Tunnel](./tunnel/ssh_tunnel.md) | 自己管理主機或開發測試 | 連線加密，不需公開網頁服務 |
| [Ngrok](./tunnel/ngrok_tunnel.md) | 暫時分享測試成果 | 快速取得公開網址 |
| [Cloudflare Tunnel](./tunnel/cloudflare_tunnel.md) | 長期對外提供服務 | 可使用自己的網域，不需在路由器開放連接埠 |

使用 Cloudflare Tunnel 前，請先完成[網域與 Cloudflare DNS 設定](./tunnel/cloudflare_dns_github_page.md)。

> 服務公開後，任何人都能開啟登入頁。請先設定高強度密碼，並關閉不需要的註冊功能。

## Docker 教材

完整的學習順序請看 [Docker 總覽](./Docker/README.md)。

| 教材 | 內容 |
| --- | --- |
| [安裝 Docker](./Docker/raspberry安裝docker.md) | 測試容器顯示 `Hello from Docker!` |
| [容器化基礎](./Docker/Docker容器化基礎與n8n部署準備.md) | 在瀏覽器開啟第一個容器中的網頁 |
| [docker run 常用參數](./Docker/Docker_Run.md) | 兩個容器能用名稱互相連線 |
| [用 Volume 保存資料](./Docker/DockerVolume.md) | 刪除容器後，資料仍然存在 |
| [使用 Docker Hub](./Docker/Docker_Hub介紹.md) | 選擇支援 Raspberry Pi 的映像檔 |
| [撰寫 Dockerfile](./Docker/DockerFile說明.md) | 把 Python 網頁製作成映像檔 |
| [使用 Docker Compose](./Docker/DockerCompose.md) | 一個指令啟動 WordPress 與資料庫 |
| [部署 n8n](./Docker/部署n8n.md) | 重建容器後，工作流程仍然存在 |
| [常用指令速查](./Docker/Docker常用的指令.md) | 依用途查詢指令 |

## 進階應用

- [檔案伺服器](./file_server安裝流程說明/README.md)：讓其他裝置存取 Raspberry Pi 上的檔案。
- [前端開發環境](./前端開發環境配置/README.md)：建立 JavaScript、TypeScript 與 React 專案，並部署到 Raspberry Pi。
