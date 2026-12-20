[課程總覽](../README.md) › [遠端連線總覽](./README.md) › 04 網域與 Cloudflare DNS

**學習進度** ｜ [01 認識區域網路](./local_network.md) ｜ [02 SSH Tunnel](./ssh_tunnel.md) ｜ [03 使用 ngrok 暫時分享](./ngrok_tunnel.md) ｜ **04 網域與 Cloudflare DNS** ｜ [05 Cloudflare Tunnel](./cloudflare_tunnel.md)

# 04 網域與 Cloudflare DNS

**本章導覽** ｜ [認識網域與 DNS](#認識網域與-dns) ｜ [將網域交給 Cloudflare](#將網域交給-cloudflare) ｜ [連接 GitHub Pages](#連接-github-pages) ｜ [認識常用設定](#認識常用設定) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

履歷網站的網址是 `username.github.io/profile` 時，不容易記住。購買自己的網域後，可以改成 `profile.example.com`。本章把網域交給 Cloudflare 管理，並連接到 GitHub Pages。

只打算使用 Cloudflare Tunnel 時，完成[將網域交給 Cloudflare](#將網域交給-cloudflare)後，即可前往下一章。

## 認識網域與 DNS

![在註冊商購買網域，由 Cloudflare 的 DNS 回答位置，訪客再連到 GitHub Pages](./images/domain-flow.svg)

| 名稱 | 用途 | 比喻 |
| --- | --- | --- |
| **網域（Domain）** | 容易記住的名稱，例如 `example.com` | 公司名稱 |
| **網域註冊商（Registrar）** | 購買與續約網域，例如 GoDaddy | 登記機關 |
| **網域名稱系統（DNS）** | 查詢名稱對應的位置 | 電話簿 |
| **名稱伺服器（Nameserver）** | 指定由誰回答 DNS 查詢 | 負責查號的服務台 |

購買網域的公司與管理 DNS 的公司可以不同。將名稱伺服器改為 Cloudflare 後，DNS 紀錄就要在 Cloudflare 修改，原註冊商只負責續約。

## 將網域交給 Cloudflare

以下用 `example.com` 說明，請換成自己的網域。

1. 在網域註冊商購買網域。比較價格時，也要查看 **第二年的續約費用**。
2. 登入 [Cloudflare](https://dash.cloudflare.com/)，新增這個網域並選擇免費方案。
3. 檢查 Cloudflare 找到的 DNS 紀錄。網域已有網站或電子郵件時，確認紀錄沒有遺漏。
4. 複製 Cloudflare 提供的兩個名稱伺服器。
5. 在註冊商的網域設定中，確認 **DNSSEC** 已關閉。
6. 將註冊商的名稱伺服器換成 Cloudflare 提供的兩個名稱。
7. 回到 Cloudflare，等待狀態變成 **Active**。

> 已有電子郵件的網域，遺漏 `MX` 紀錄會導致無法收信。更換前請先備份原有紀錄。

### 確認設定結果

1. 在 Raspberry Pi 安裝查詢工具。

```bash
sudo apt install -y dnsutils
```

2. 查詢名稱伺服器。

```bash
dig +short NS example.com
```

**預期結果**：顯示兩個以 `.ns.cloudflare.com.` 結尾的名稱。仍是舊名稱時，請稍後再查詢，更新最久可能需要一天。

Windows 可以改用 `nslookup -type=NS example.com`。

## 連接 GitHub Pages

開始前，GitHub Pages 應已能用 `username.github.io` 的網址開啟。

> **先在 GitHub 填寫網域，再新增 DNS 紀錄。** 順序相反時，其他人可能搶先在 GitHub 使用你的子網域。

### 在 GitHub 填寫網域

1. 開啟儲存庫（Repository）的 **Settings → Pages**。
2. 在 **Custom domain** 填入 `profile.example.com`。
3. 按下 **Save**。這時顯示 DNS 檢查失敗是正常的。

### 在 Cloudflare 新增紀錄

1. 開啟網域的 **DNS → Records**。
2. 新增下列紀錄。

| 欄位 | 填入內容 |
| --- | --- |
| Type | `CNAME` |
| Name | `profile` |
| Target | `username.github.io`，不要加上儲存庫名稱 |
| Proxy status | **DNS only**（灰色雲朵） |

3. 查詢紀錄是否生效。

```bash
dig +short CNAME profile.example.com
```

**預期結果**：顯示 `username.github.io.`。

### 啟用 HTTPS

1. 回到 GitHub 的 **Settings → Pages**。
2. 等待 DNS 檢查通過。
3. 勾選 **Enforce HTTPS**。憑證尚未完成時無法勾選，請稍後再試。
4. 開啟 `https://profile.example.com`。

**預期結果**：顯示 GitHub Pages 的內容，瀏覽器沒有安全警告。

## 認識常用設定

### A 與 CNAME 紀錄

| 類型 | 指向 | 使用時機 |
| --- | --- | --- |
| `A` | IP 位址 | 已知伺服器（Server）的公開 IP |
| `CNAME` | 另一個網域名稱 | 子網域連到 GitHub Pages 等服務 |

Cloudflare Tunnel 會自動建立紀錄，不需要手動新增。

### 灰色雲朵與橘色雲朵

| 狀態 | 連線方式 | DNS 查詢結果 |
| --- | --- | --- |
| DNS only（灰色） | 訪客直接連到網站 | 顯示原本的位置 |
| Proxied（橘色） | 經過 Cloudflare | 顯示 Cloudflare 的 IP |

GitHub Pages 使用灰色雲朵即可。需要 Cloudflare 的快取或防護時，先等 HTTPS 正常，再改成橘色，並將 Cloudflare 的 SSL/TLS 模式設為 **Full**，避免網頁不斷重新導向。

[↑ 回到本章導覽](#04-網域與-cloudflare-dns)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| Cloudflare 一直沒有變成 Active | 用 `dig` 檢查名稱伺服器，並確認註冊商的 DNSSEC 已關閉 |
| `DNS check unsuccessful` | 檢查 CNAME，並暫時改成灰色雲朵 |
| 無法勾選 Enforce HTTPS | 等待憑證完成，期間不要反覆修改網域 |
| 自訂網域出現 GitHub 的 404 | 確認 GitHub 已填入相同網域，且 Pages 已成功發布 |
| `ERR_TOO_MANY_REDIRECTS` | 將 Cloudflare 的 SSL/TLS 模式改成 **Full** |
| 有時正常，有時顯示舊內容 | 各地 DNS 更新時間不同，可用無痕視窗測試並稍後再試 |

## 自我檢核

- `dig` 能查到 Cloudflare 的名稱伺服器。
- 能說明為什麼要先在 GitHub 填寫網域。
- 能說明灰色與橘色雲朵的差別。

[⬅️ 03 使用 ngrok 暫時分享](./ngrok_tunnel.md) ｜ [🏠 回總覽](./README.md) ｜ [05 Cloudflare Tunnel ➔](./cloudflare_tunnel.md)
