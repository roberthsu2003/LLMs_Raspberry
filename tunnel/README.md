[🏠 課程總覽](../README.md) › 遠端連線總覽

# 從其他地方連線到 Raspberry Pi

在教室可以開啟 Raspberry Pi 的 Open WebUI，回家後卻連不上。原因是 Raspberry Pi 位於 **區域網路（Local Area Network，LAN）** 內，外面的裝置無法直接找到它。本單元依照不同需求，說明如何安全地建立連線。

## 選擇連線方式

| 你的需求 | 建議方式 | 需要準備 |
| --- | --- | --- |
| 電腦與 Raspberry Pi 在同一個網路 | [區域網路](./local_network.md) | 不需要額外設定 |
| 只讓自己使用尚未公開的服務 | [SSH Tunnel](./ssh_tunnel.md) | 能用 SSH 登入 Raspberry Pi |
| 暫時分享測試成果 | [ngrok](./ngrok_tunnel.md) | ngrok 帳號 |
| 長期使用自己的網址 | [Cloudflare Tunnel](./cloudflare_tunnel.md) | 網域與 Cloudflare 帳號 |

> 取得公開網址後，任何人都能嘗試開啟服務。公開前，請先建立管理員帳號並使用高強度密碼。不要公開 Ollama 的 11434 或資料庫，因為它們預設沒有登入保護。

## 先備知識與環境需求

- 能[使用 SSH 登入 Raspberry Pi](../pi安裝流程說明/02_開機與SSH連線.md)。
- 認識[常用的 Linux 指令](../Linux指令操作說明/README.md)。
- 練習公開 Open WebUI 時，已能在區域網路開啟 `http://<樹莓派IP>:8080`。

## 章節導覽

| 章節 | 完成後會看到 |
| --- | --- |
| [01 認識區域網路](./local_network.md) | 從電腦開啟 Raspberry Pi 的服務 |
| [02 SSH Tunnel](./ssh_tunnel.md) | 在電腦使用沒有公開的網頁與 Jupyter |
| [03 使用 ngrok 暫時分享](./ngrok_tunnel.md) | 手機用公開網址開啟測試網頁 |
| [04 網域與 Cloudflare DNS](./cloudflare_dns_github_page.md) | 使用自己的網域開啟 GitHub Pages |
| [05 Cloudflare Tunnel](./cloudflare_tunnel.md) | 長期使用自己的網址開啟 Open WebUI |

## 補充資料

- [`docker-compose.yml`](./docker-compose.yml)：單獨執行 Cloudflare Tunnel，用法請看[第 05 章](./cloudflare_tunnel.md#使用-docker-執行)。
- [Docker Compose 部署單元](../Docker_compose快速部署open-webui/README.md)：同時部署 Open WebUI 與 Cloudflare Tunnel。
- [`Cloudflare_Tunnel_Guide.pptx`](./Cloudflare_Tunnel_Guide.pptx)：網域轉移的課堂簡報。

[🏠 回課程總覽](../README.md)
