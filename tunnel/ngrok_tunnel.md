[課程總覽](../README.md) › [遠端連線總覽](./README.md) › 03 使用 ngrok 暫時分享

**學習進度** ｜ [01 認識區域網路](./local_network.md) ｜ [02 SSH Tunnel](./ssh_tunnel.md) ｜ **03 使用 ngrok 暫時分享** ｜ [04 網域與 Cloudflare DNS](./cloudflare_dns_github_page.md) ｜ [05 Cloudflare Tunnel](./cloudflare_tunnel.md)

# 03 使用 ngrok 暫時分享

**本章導覽** ｜ [安裝 ngrok](#安裝-ngrok) ｜ [公開測試網頁](#公開測試網頁) ｜ [加上密碼](#加上密碼) ｜ [搭配 Open WebUI 使用](#搭配-open-webui-使用) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

網頁剛完成，想請客戶先試用，但還沒有網域也不打算長期公開。**ngrok** 可以在幾個步驟內產生公開的 HTTPS 網址，測試完成後關閉即可。

![手機連到 ngrok 的公開網址，ngrok 再透過 Raspberry Pi 建立的連線取得網頁](./images/ngrok-flow.svg)

Raspberry Pi 會主動連到 ngrok，因此不需要修改路由器（Router）設定。

| 適合 | 不適合 |
| --- | --- |
| 短期展示、課堂練習 | 長期且多人使用的服務 |
| 測試其他系統傳來的通知（Webhook） | 含有機密資料的系統 |
| 需要 HTTPS 的語音輸入 | 需要自訂網域的正式網站 |

## 安裝 ngrok

1. 在 [ngrok](https://ngrok.com/) 註冊並登入。
2. 在 Raspberry Pi 加入 ngrok 的套件來源。

```bash
curl -sSL https://ngrok-agent.s3.amazonaws.com/ngrok.asc \
  | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
echo "deb https://ngrok-agent.s3.amazonaws.com bookworm main" \
  | sudo tee /etc/apt/sources.list.d/ngrok.list
```

3. 安裝 ngrok。

```bash
sudo apt update && sudo apt install -y ngrok
```

4. 開啟 [Your Authtoken](https://dashboard.ngrok.com/get-started/your-authtoken)，複製驗證碼。
5. 儲存驗證碼，將 `你的驗證碼` 換成複製的內容。

```bash
ngrok config add-authtoken 你的驗證碼
```

**預期結果**：顯示 `Authtoken saved to configuration file`。

> 驗證碼等同 ngrok 帳號的金鑰（Key），不可寫入教材、截圖或 GitHub。

## 公開測試網頁

1. 依照[第 02 章](./ssh_tunnel.md#在-raspberry-pi-建立測試網頁)啟動 8899 的測試網頁。
2. 在另一個終端機啟動 ngrok。

```bash
ngrok http 8899
```

3. 找到 `Forwarding` 右方以 `https://` 開頭的網址。
4. 關閉手機的 Wi-Fi，用行動網路開啟該網址。
5. 免費方案會先顯示提醒頁，確認網址正確後按下 **Visit Site**。

**預期結果**：手機顯示 `Hello from Raspberry Pi`，終端機同時出現連線紀錄。

6. 完成後按 `Ctrl + C`。公開網址會立即停止服務。

## 加上密碼

測試網頁沒有登入功能時，可以要求訪客先輸入帳號與密碼。

1. 複製設定範本。從專案根目錄執行。

```bash
cp tunnel/ngrok-policy.example.yml ngrok-policy.yml
```

2. 執行 `nano ngrok-policy.yml`，換成自己的帳號與密碼。密碼至少 8 個字元。

```yaml
on_http_request:
  - actions:
      - type: basic-auth
        config:
          credentials:
            - "demo:請換成自己的密碼"
```

3. 使用設定檔啟動。

```bash
ngrok http 8899 --traffic-policy-file ngrok-policy.yml
```

**預期結果**：開啟網址時會先要求輸入帳號與密碼。

> 舊教材的 `--auth` 參數已不適用，請改用上方做法。

## 搭配 Open WebUI 使用

Open WebUI 的語音輸入需要 HTTPS，可以使用 ngrok 測試。

1. 確認已建立管理員帳號。
2. 執行下列指令。

```bash
ngrok http 8080
```

3. 開啟 `https://` 網址並登入。

**預期結果**：使用語音輸入時，瀏覽器會詢問是否允許使用麥克風。

> Open WebUI 已有登入功能，**不要再加上前一節的密碼**。兩者使用相同的驗證欄位，可能導致登入後無法使用。

[↑ 回到本章導覽](#03-使用-ngrok-暫時分享)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `ERR_NGROK_8012` | ngrok 連不到本機服務，確認服務已啟動且埠號（Port）正確 |
| `ERR_NGROK_4018` | 尚未儲存驗證碼，重新執行 `ngrok config add-authtoken` |
| 每次都出現提醒頁 | 免費方案的正常行為，用來提醒訪客注意可疑網站 |
| 突然無法使用 | 免費方案有每月用量上限，請查看[目前的限制](https://ngrok.com/docs/pricing-limits/free-plan-limits) |
| SSH 中斷後網址失效 | ngrok 也會一起停止，長期使用請改用[第 05 章](./cloudflare_tunnel.md) |

## 自我檢核

- 能使用手機行動網路開啟測試網頁。
- 按下 `Ctrl + C` 後，公開網址無法再使用。
- 能說明為什麼測試網頁需要加上密碼。

[⬅️ 02 SSH Tunnel](./ssh_tunnel.md) ｜ [🏠 回總覽](./README.md) ｜ [04 網域與 Cloudflare DNS ➔](./cloudflare_dns_github_page.md)
