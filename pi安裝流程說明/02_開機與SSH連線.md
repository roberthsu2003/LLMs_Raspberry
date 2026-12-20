[課程總覽](../README.md) › [安裝 Raspberry Pi](./README.md) › 02 開機與 SSH 連線

**學習進度** ｜ [01 安裝作業系統](./01_安裝作業系統.md) ｜ **02 開機與 SSH 連線** ｜ [03 更新與系統設定](./03_更新與系統設定.md) ｜ [04 網路與遠端桌面](./04_網路與遠端桌面.md)

# 02 開機與 SSH 連線

**本章導覽** ｜ [第一次開機](#第一次開機) ｜ [從電腦連線](#從電腦連線) ｜ [使用金鑰登入](#使用金鑰登入) ｜ [安全關機](#安全關機) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

Raspberry Pi 放在書桌角落，沒有連接螢幕，也能用自己的電腦操作。**SSH（Secure Shell）** 會建立加密連線，讓電腦的終端機直接在 Raspberry Pi 執行指令。

## 第一次開機

1. 將 microSD 卡插入 Raspberry Pi。
2. 使用網路線時，先連接到路由器。
3. 最後接上電源。

**預期結果**：電源燈亮起，狀態燈開始閃爍。第一次開機會調整磁碟空間並自動重新啟動，請等待數分鐘，不要拔除電源。

<details>
<summary>使用螢幕與鍵盤設定</summary>

沒有在 Imager 預先設定時，請在接上電源前連接螢幕、鍵盤與滑鼠。Raspberry Pi 5 與 4 使用 micro HDMI，請接到靠近電源的接口。

1. 依畫面選擇國家、語言與時區。
2. 建立自己的帳號與密碼。
3. 選擇 Wi-Fi 並輸入密碼。
4. 完成後重新啟動。
5. 開啟終端機，執行 `sudo raspi-config`。
6. 選擇 **Interface Options**，再選擇 **SSH**，開啟後離開。

</details>

## 從電腦連線

電腦與 Raspberry Pi 必須連到同一個網路。

![電腦透過同一個路由器，用 SSH 連到 Raspberry Pi](./images/ssh-connection.svg)

1. 在 macOS 開啟「終端機」，在 Windows 開啟 **PowerShell**。
2. 使用帳號與主機名稱連線。將 `amy` 與 `my-pi` 換成自己的設定。

```bash
ssh amy@my-pi.local
```

3. 第一次連線會詢問是否信任這台裝置，輸入 `yes`。
4. 輸入密碼。畫面不會顯示任何文字，這是正常現象。

**預期結果**：提示文字變成 `amy@my-pi:~ $`，表示接下來的指令會在 Raspberry Pi 執行。

5. 確認系統是 64 位元。

```bash
uname -m
```

**預期結果**：顯示 `aarch64`。

想離開時輸入 `exit`，Raspberry Pi 會繼續運作。

### 找不到主機名稱時使用 IP

1. 登入路由器的管理頁面，在已連線裝置中尋找 `my-pi`。能使用螢幕時，也可以在 Raspberry Pi 執行 `hostname -I`。
2. 使用 IP 連線。

```bash
ssh amy@192.168.1.50
```

IP 可能在重新開機後改變。想保持相同，請在路由器設定 **DHCP 保留（DHCP Reservation）**。

## 使用金鑰登入

密碼可能被猜到，每次輸入也不方便。SSH 金鑰（Key）由兩個檔案組成：**私密金鑰** 留在自己的電腦，**公開金鑰** 放到 Raspberry Pi。

1. 在 **自己的電腦** 確認是否已有金鑰。

```bash
ls ~/.ssh/id_ed25519.pub
```

2. 找不到檔案時，建立新的金鑰。依畫面按下 Enter 使用預設位置，並設定一組保護密碼。已有金鑰時，請略過這一步，避免覆寫。

```bash
ssh-keygen -t ed25519
```

3. 將公開金鑰傳送到 Raspberry Pi。

macOS 或 Linux：

```bash
ssh-copy-id amy@my-pi.local
```

Windows PowerShell：

```powershell
type $env:USERPROFILE\.ssh\id_ed25519.pub | ssh amy@my-pi.local "umask 077; mkdir -p ~/.ssh; cat >> ~/.ssh/authorized_keys"
```

4. 重新連線。

```bash
ssh amy@my-pi.local
```

**預期結果**：不再詢問 Raspberry Pi 的密碼。若設定了保護密碼，會改為詢問金鑰的保護密碼。

> `id_ed25519` 是私密金鑰，不可傳送給他人或上傳到 GitHub。只有檔名結尾是 `.pub` 的公開金鑰可以分享。

## 安全關機

直接拔除電源，可能損壞正在寫入的資料。

1. 關閉系統。

```bash
sudo shutdown -h now
```

2. 等待狀態燈停止閃爍，再拔除電源。

只想重新開機時，執行 `sudo reboot`。

**預期結果**：SSH 連線會中斷。重新開機後等待片刻，即可再次連線。

[↑ 回到本章導覽](#02-開機與-ssh-連線)

## 常見問題

| 現象 | 原因與處理方式 |
| --- | --- |
| `Could not resolve hostname` | 電腦找不到主機名稱，改用 IP 連線 |
| `Connection timed out` | 確認兩台裝置在同一個網路，並檢查 IP。訪客 Wi-Fi 常會禁止裝置互相連線 |
| `Connection refused` | 已找到裝置，但 SSH 沒有開啟。接上螢幕，用 `sudo raspi-config` 開啟 |
| `Permission denied` | 帳號或密碼錯誤，請確認使用 Imager 設定的帳號 |
| `REMOTE HOST IDENTIFICATION HAS CHANGED!` | 重新安裝系統後會出現。確認是自己的裝置後，執行 `ssh-keygen -R my-pi.local`，再重新連線 |
| 電源燈亮起，但狀態燈沒有閃爍 | 重新插入記憶卡。仍無法啟動時，重新寫入系統 |
| 一直無法連上 Wi-Fi | 檢查名稱與密碼，或先用網路線連線。公司與學校需要網頁登入的 Wi-Fi 通常無法使用 |

## 自我檢核

- 能從自己的電腦登入 Raspberry Pi。
- `uname -m` 顯示 `aarch64`。
- 能說明哪一個金鑰檔案不可分享。
- 能用指令安全關機。

[⬅️ 01 安裝作業系統](./01_安裝作業系統.md) ｜ [🏠 回總覽](./README.md) ｜ [03 更新與系統設定 ➔](./03_更新與系統設定.md)
