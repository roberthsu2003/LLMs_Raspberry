[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 05 程式執行與系統服務

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ **05 程式執行與系統服務** ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 05 程式執行與系統服務

**本章導覽** ｜ [前景與背景](#前景與背景) ｜ [關閉視窗後繼續執行](#關閉視窗後繼續執行) ｜ [建立系統服務](#建立系統服務) ｜ [測試自動重新執行](#測試自動重新執行) ｜ [管理服務](#管理服務) ｜ [自己改改看](#自己改改看) ｜ [移除練習服務](#移除練習服務) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

在終端機啟動程式後，關閉視窗，網頁也跟著無法使用。長時間運作的程式不應依賴終端機，而要交給 **systemd** 管理。它會在開機時啟動程式，並在程式意外停止時重新執行。

![直接執行、背景執行與系統服務三種方式的差別](../images/process-modes.svg)

| 方式 | 不占用終端機 | 關閉視窗後繼續 | 停止後自動重啟 | 開機時啟動 |
| --- | --- | --- | --- | --- |
| 直接執行 | 否 | 否 | 否 | 否 |
| 加上 `&` | 是 | 不一定 | 否 | 否 |
| `nohup` 加上 `&` | 是 | 是 | 否 | 否 |
| systemd 服務 | 是 | 是 | 是 | 是 |

## 前景與背景

1. 執行一個等待 300 秒的指令。

```bash
sleep 300
```

**預期結果**：無法輸入其他指令。這種方式稱為 **前景執行（Foreground）**。

2. 按 `Ctrl + C` 中斷。
3. 加上 `&`，改成 **背景執行（Background）**。

```bash
sleep 300 &
```

**預期結果**：顯示類似 `[1] 12345`，並能繼續輸入指令。`1` 是工作編號，`12345` 是程序編號（PID）。

### 切換前景與背景

| 想做的事 | 操作 |
| --- | --- |
| 列出背景工作 | `jobs -l` |
| 移到前景 | `fg %1` |
| 暫停前景工作 | `Ctrl + Z` |
| 讓暫停的工作在背景繼續 | `bg %1` |
| 結束工作 | `kill %1` |

1. 執行 `fg %1`，將工作移到前景。
2. 按 `Ctrl + Z` 暫停。
3. 執行 `bg %1`，讓它在背景繼續。
4. 執行 `kill %1` 結束。
5. 執行 `jobs`，確認工作已結束。

**預期結果**：暫停時顯示 `Stopped`，結束後顯示 `Terminated`。

## 關閉視窗後繼續執行

直接關閉終端機視窗時，系統會送出「連線中斷」的訊號（SIGHUP），背景工作通常也會停止。`nohup` 可以忽略這個訊號。

1. 使用 `nohup` 執行。

```bash
nohup sleep 300 > ~/sleep.log 2>&1 &
```

`> ~/sleep.log 2>&1` 會將一般訊息與錯誤訊息都存到檔案。

2. 關閉視窗，再重新用 SSH 連線。
3. 確認程式仍在執行。

```bash
pgrep -a sleep
```

**預期結果**：顯示 `sleep 300`。

4. 結束練習程式。

```bash
pkill -x -u "$USER" sleep
```

`nohup` 適合執行一次性的長時間工作。重新開機或程式發生錯誤後，它不會重新執行。

[↑ 回到本章導覽](#05-程式執行與系統服務)

## 建立系統服務

以下建立一個每 5 秒輸出時間的服務。

1. 建立程式。

```bash
sudo nano /usr/local/bin/hello-service.sh
```

```bash
#!/bin/bash
while true
do
  echo "服務正在執行：$(date '+%H:%M:%S')"
  sleep 5
done
```

2. 設定權限。

```bash
sudo chmod 755 /usr/local/bin/hello-service.sh
```

3. 先直接執行，確認程式正常，再按 `Ctrl + C` 停止。

```bash
/usr/local/bin/hello-service.sh
```

4. 建立服務設定檔。

```bash
sudo nano /etc/systemd/system/hello.service
```

```ini
[Unit]
Description=Hello 練習服務

[Service]
ExecStart=/usr/local/bin/hello-service.sh
Restart=always
RestartSec=3
DynamicUser=yes

[Install]
WantedBy=multi-user.target
```

5. 讓 systemd 讀取新的設定。

```bash
sudo systemctl daemon-reload
```

6. 立即啟動，並設為開機時啟動。

```bash
sudo systemctl enable --now hello.service
```

7. 查看狀態，按 `q` 離開。

```bash
systemctl status hello.service
```

**預期結果**：顯示 `active (running)`。

8. 查看最近五筆紀錄。

```bash
sudo journalctl -u hello.service -n 5 --no-pager
```

**預期結果**：每隔 5 秒有一筆「服務正在執行」。

### 讀懂設定

| 設定 | 用途 |
| --- | --- |
| `ExecStart` | 要執行的程式，必須使用完整路徑 |
| `Restart=always` | 程式停止後自動重新執行 |
| `RestartSec=3` | 等待 3 秒再重新執行 |
| `DynamicUser=yes` | 使用權限很低的臨時帳號。程式需要讀寫自己的檔案時，改用 `User=amy` |
| `WantedBy=multi-user.target` | 系統完成開機後啟動 |

沒有設定帳號時，服務會使用 root。程式一旦有漏洞，整個系統都會受到影響。

## 測試自動重新執行

1. 查看目前的程序編號。

```bash
systemctl show hello.service -p MainPID
```

2. 強制結束程式，模擬發生錯誤。

```bash
sudo systemctl kill --signal=SIGKILL hello.service
```

3. 等待 5 秒，再查看一次。

```bash
sleep 5; systemctl show hello.service -p MainPID
```

**預期結果**：程序編號已改變，表示 systemd 重新執行了程式。

## 管理服務

| 想做的事 | 指令 |
| --- | --- |
| 啟動、停止、重新啟動 | `sudo systemctl start`、`stop`、`restart` 加上服務名稱 |
| 設定、取消開機時啟動 | `sudo systemctl enable`、`disable` 加上服務名稱 |
| 查看狀態 | `systemctl status hello.service` |
| 持續查看紀錄 | `sudo journalctl -u hello.service -f` |
| 列出啟動失敗的服務 | `systemctl --failed` |

使用 `systemctl stop` 停止時，即使設定 `Restart=always` 也不會重新執行。

本專案的 [Ollama](../../ollama安裝流程說明/README.md)、Docker 與 [Cloudflare Tunnel](../../tunnel/README.md) 都能使用相同的指令管理。

## 自己改改看

將輸出間隔改成 2 秒，並讓修改生效。

<details>
<summary>參考答案</summary>

1. 執行 `sudo nano /usr/local/bin/hello-service.sh`，將 `sleep 5` 改成 `sleep 2`。
2. 執行 `sudo systemctl restart hello.service`。
3. 用 `sudo journalctl -u hello.service -f` 確認間隔。

只修改程式時，重新啟動服務即可。修改 `.service` 檔案時，還要先執行 `sudo systemctl daemon-reload`。

</details>

## 移除練習服務

1. 停止並取消開機時啟動。

```bash
sudo systemctl disable --now hello.service
```

2. 刪除服務設定與程式。

```bash
sudo rm /etc/systemd/system/hello.service /usr/local/bin/hello-service.sh
```

3. 重新讀取設定。

```bash
sudo systemctl daemon-reload
```

**預期結果**：執行 `systemctl status hello.service` 顯示找不到服務。

[↑ 回到本章導覽](#05-程式執行與系統服務)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `status=203/EXEC` | 檢查 `ExecStart` 路徑、執行權限，以及第一行是否為 `#!/bin/bash` |
| `Unit hello.service not found` | 檢查檔名與位置，再執行 `daemon-reload` |
| `Start request repeated too quickly` | 程式一啟動就停止，請用 `journalctl` 查看原因 |
| 直接執行正常，成為服務後失敗 | 服務不會讀取 `~/.bashrc`，請看[第 06 章](../06_環境變數與PATH/README.md) |
| 修改設定後沒有變化 | 執行 `daemon-reload`，再重新啟動服務 |

## 自我檢核

- 能說明 `nohup` 與 systemd 的差別。
- 服務被強制結束後，會自動重新執行。
- 能用 `journalctl` 查看服務的紀錄。

[⬅️ 04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [🏠 回總覽](../README.md) ｜ [06 環境變數與 PATH ➔](../06_環境變數與PATH/README.md)
