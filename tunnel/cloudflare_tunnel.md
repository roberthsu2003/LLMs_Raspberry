[課程總覽](../README.md) › [遠端連線總覽](./README.md) › 05 Cloudflare Tunnel

**學習進度** ｜ [01 認識區域網路](./local_network.md) ｜ [02 SSH Tunnel](./ssh_tunnel.md) ｜ [03 使用 ngrok 暫時分享](./ngrok_tunnel.md) ｜ [04 網域與 Cloudflare DNS](./cloudflare_dns_github_page.md) ｜ **05 Cloudflare Tunnel**

# 05 Cloudflare Tunnel

**本章導覽** ｜ [步驟一：準備網域](#步驟一準備網域) ｜ [步驟二：建立 Tunnel](#步驟二建立-tunnel) ｜ [步驟三：設定公開網址](#步驟三設定公開網址) ｜ [步驟四：確認連線](#步驟四確認連線) ｜ [使用 Docker 執行](#使用-docker-執行) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

希望團隊每天都能用 `https://ai.example.com` 開啟 Open WebUI 時，適合使用 **Cloudflare Tunnel**。Raspberry Pi 執行 `cloudflared` 程式，主動連到 Cloudflare，再由 Cloudflare 把訪客的連線轉送回來。

![訪客連到 Cloudflare，再經由 Raspberry Pi 的 cloudflared 連到 Open WebUI](./images/cloudflare-flow.svg)

| 比較 | 在路由器開放埠號（Port Forwarding） | Cloudflare Tunnel |
| --- | --- | --- |
| 路由器（Router）設定 | 需要開放埠號 | 不需修改 |
| 公開 IP | 需要，而且會被看到 | 不需要 |
| HTTPS | 自己設定憑證 | 由 Cloudflare 提供 |
| 登入保護 | 由服務自己負責 | 由服務自己負責，也能另外加上限制 |

> Tunnel 只負責安全地傳送資料，**不會自動限制誰能使用**。請先在區域網路建立 Open WebUI 的管理員帳號，再設定公開網址。

## 步驟一：準備網域

1. 依照[第 04 章](./cloudflare_dns_github_page.md#將網域交給-cloudflare)，將網域交給 Cloudflare。
2. 確認 Cloudflare 顯示 **Active**。
3. 在區域網路開啟 `http://<樹莓派IP>:8080`，確認 Open WebUI 正常。

## 步驟二：建立 Tunnel

1. 登入 [Cloudflare](https://dash.cloudflare.com/)，開啟 **Networking → Tunnels**。
2. 按下 **Create Tunnel**。
3. 輸入名稱，例如 `raspberry-pi`，再按下 **Create Tunnel**。
4. 選擇作業系統與架構。Raspberry Pi OS 64 位元請選擇 **Debian** 與 **arm64**。

接著選擇一種執行方式。

| 方式 | 適合情況 | 接下來 |
| --- | --- | --- |
| 直接安裝 | 第一次練習，或 Open WebUI 使用主機網路 | 繼續下方步驟 |
| Docker | 已熟悉 Docker，希望用設定檔管理 | [使用 Docker 執行](#使用-docker-執行) |

5. 複製 Cloudflare 顯示的安裝指令，在 Raspberry Pi 依序執行。
6. 確認服務正在執行。

```bash
sudo systemctl status cloudflared --no-pager
```

**預期結果**：終端機顯示 `active (running)`，Cloudflare 的 Tunnel 狀態為 **Healthy**。

> 安裝指令中 `eyJ` 開頭的長文字是權杖（Token）。取得它的人可以冒用你的 Tunnel，因此不可放入截圖或 GitHub。

## 步驟三：設定公開網址

1. 在 **Networking → Tunnels** 選擇剛才的 Tunnel。
2. 開啟 **Routes**，按下 **Add route**。
3. 選擇 **Published application**。
4. 填入子網域 `ai`，並選擇自己的網域。
5. 依下表填入 **Service URL**。
6. 按下 **Add route**。Cloudflare 會自動建立 DNS 紀錄。

| `cloudflared` 的執行方式 | Open WebUI 的啟動方式 | Service URL |
| --- | --- | --- |
| 直接安裝，或 Docker 主機網路 | 主機網路 | `http://localhost:8080` |
| 直接安裝，或 Docker 主機網路 | `docker run -p 3000:8080` | `http://localhost:3000` |
| Docker 橋接網路 | 兩者在同一個 Docker 網路 | `http://open-webui:8080` |

> 子網域請使用英文、數字與連字號，例如 `open-webui`。不要使用底線，也不要使用 `ai.team` 這類多層名稱，免費憑證不包含多層子網域。

Cloudflare 的畫面可能更新。找不到選項時，請參考[官方步驟](https://developers.cloudflare.com/tunnel/setup/)。

## 步驟四：確認連線

1. 關閉手機的 Wi-Fi，改用行動網路。
2. 開啟 `https://ai.example.com`。
3. 登入 Open WebUI 並傳送一則訊息。

**預期結果**：瀏覽器沒有安全警告，並能正常取得回答。

### 限制可以使用的人

1. 在 Open WebUI 開啟 **管理員控制台 → 設定 → 驗證**。
2. 關閉 **新註冊使用者**。
3. 登出後重新開啟公開網址。

**預期結果**：只能登入，無法建立新帳號。

需要在登入頁前再加一層保護時，可使用 [Cloudflare Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/)，限制只有指定的電子郵件能開啟網站。

## 使用 Docker 執行

本單元的設定檔只執行 `cloudflared`，適合公開 Raspberry Pi 上已經啟動的服務。想同時部署 Open WebUI，請使用 [Docker Compose 部署單元](../Docker_compose快速部署open-webui/README.md)。

```yaml
name: cloudflare-tunnel

services:
  cloudflared:
    image: cloudflare/cloudflared:latest
    container_name: cloudflared
    restart: unless-stopped
    network_mode: host # 使用 Raspberry Pi 的網路，才能用 localhost 找到其他服務
    command: tunnel run
    environment:
      TUNNEL_TOKEN: ${CLOUDFLARE_TOKEN:?請先在 .env 填入 Cloudflare 權杖}
```

1. 已經直接安裝 `cloudflared` 時，先移除服務，避免重複執行。

```bash
sudo cloudflared service uninstall
```

2. 從專案根目錄進入資料夾。

```bash
cd tunnel
```

3. 複製設定範本。

```bash
cp .env.example .env
```

4. 執行 `nano .env`，在 `CLOUDFLARE_TOKEN=` 後方貼上權杖。只貼 `eyJ` 開頭的文字，不要包含其他指令。
5. 啟動服務。

```bash
docker compose up -d
```

6. 查看紀錄。

```bash
docker compose logs --tail 20
```

**預期結果**：出現 `Registered tunnel connection`，Cloudflare 的狀態為 **Healthy**。完成後，繼續[步驟三](#步驟三設定公開網址)。

<details>
<summary>為什麼不能直接使用 Cloudflare 顯示的 Docker 指令</summary>

Cloudflare 提供的 `docker run` 指令適合快速測試，長期使用時有三個問題。

- 沒有使用主機網路，容器（Container）內的 `localhost` 會指向容器自己，無法找到 Open WebUI。
- 沒有在背景執行，關閉終端機後就會停止。
- 沒有設定自動重新啟動，Raspberry Pi 重新開機後要手動執行。

本單元的設定檔已處理這三個問題。

</details>

[↑ 回到本章導覽](#05-cloudflare-tunnel)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `Error 1033` | `cloudflared` 沒有連線，檢查服務狀態與權杖 |
| `502 Bad Gateway` | Tunnel 已連線，但找不到 Open WebUI。檢查 Service URL |
| `Provided Tunnel token is not valid` | 重新複製完整權杖 |
| Tunnel 一直無法連線 | 學校或公司可能限制對外的 7844 埠號，請詢問網路管理人員 |
| 找不到網址 | 確認 DNS 有自動新增紀錄，並稍後再試 |
| 權杖不小心公開 | 在 Tunnel 的 **Overview** 選擇 **Rotate token**，並中斷所有連線，再使用新權杖 |

## 自我檢核

- 關閉 Wi-Fi 的手機能開啟公開網址。
- Raspberry Pi 重新開機後，Tunnel 會自動恢復。
- 能從 `1033` 與 `502` 判斷問題在 Tunnel 或 Open WebUI。
- 權杖沒有出現在 `git status` 顯示的檔案中。

[⬅️ 04 網域與 Cloudflare DNS](./cloudflare_dns_github_page.md) ｜ [🏠 回總覽](./README.md)
