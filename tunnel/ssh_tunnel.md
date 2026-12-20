[課程總覽](../README.md) › [遠端連線總覽](./README.md) › 02 SSH Tunnel

**學習進度** ｜ [01 認識區域網路](./local_network.md) ｜ **02 SSH Tunnel** ｜ [03 使用 ngrok 暫時分享](./ngrok_tunnel.md) ｜ [04 網域與 Cloudflare DNS](./cloudflare_dns_github_page.md) ｜ [05 Cloudflare Tunnel](./cloudflare_tunnel.md)

# 02 SSH Tunnel

**本章導覽** ｜ [SSH 與 SSH Tunnel 的差別](#ssh-與-ssh-tunnel-的差別) ｜ [開啟只有本機能看的網頁](#開啟只有本機能看的網頁) ｜ [實作：使用 Jupyter 寫 Python](#實作使用-jupyter-寫-python) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

有些服務只允許 Raspberry Pi 自己使用，例如管理工具或還在測試的網頁。**SSH Tunnel** 可以透過已加密的 SSH 連線，把這項服務接到自己的電腦，不必開放給其他人。

## SSH 與 SSH Tunnel 的差別

| 比較 | SSH 連線 | SSH Tunnel |
| --- | --- | --- |
| 用途 | 在遠端輸入指令 | 在自己的電腦使用遠端服務 |
| 比喻 | 坐到 Raspberry Pi 前操作 | 從 Raspberry Pi 拉一條專用延長線 |
| 指令 | `ssh pi@192.168.1.100` | `ssh -L 9000:127.0.0.1:8899 pi@192.168.1.100` |

![瀏覽器連到電腦的 9000，SSH 加密傳送後，由 Raspberry Pi 連到自己的 8899](./images/ssh-tunnel.svg)

指令中的 `-L` 可以分成三部分閱讀。

| 部分 | 意思 |
| --- | --- |
| `9000` | 自己電腦的入口 |
| `127.0.0.1` | 從 **Raspberry Pi 的角度** 看，服務在自己身上 |
| `8899` | Raspberry Pi 上服務的埠號（Port） |

> SSH Tunnel 必須能先連到 Raspberry Pi 的 SSH。不在同一個網路時，請使用 VPN，或改用[第 05 章](./cloudflare_tunnel.md)的方式。

## 開啟只有本機能看的網頁

以下使用 `pi@192.168.1.100`，請換成自己的帳號與 IP。

### 在 Raspberry Pi 建立測試網頁

1. 使用 SSH 登入 Raspberry Pi。
2. 建立資料夾並進入。

```bash
mkdir -p ~/tunnel_test && cd ~/tunnel_test
```

3. 建立網頁。

```bash
echo "<h1>Hello from Raspberry Pi</h1>" > index.html
```

4. 啟動網頁服務，只允許本機連線。

```bash
python3 -m http.server 8899 --bind 127.0.0.1
```

5. 在自己的電腦開啟 `http://192.168.1.100:8899`。

**預期結果**：無法連線。因為服務只接受 Raspberry Pi 自己的連線。

### 在電腦建立 SSH Tunnel

1. 開啟新的 PowerShell 或終端機。前一個視窗要保持執行。
2. 建立連線，並輸入 Raspberry Pi 的密碼。

```bash
ssh -N -L 9000:127.0.0.1:8899 pi@192.168.1.100
```

3. 在電腦的瀏覽器開啟 `http://localhost:9000`。

**預期結果**：看到 `Hello from Raspberry Pi`。終端機輸入密碼後沒有其他文字是正常的，`-N` 表示只建立通道，不開啟指令畫面。

4. 完成後，在兩個視窗分別按 `Ctrl + C`。

## 實作：使用 Jupyter 寫 Python

Jupyter 可以在瀏覽器寫 Python，也能執行任何程式，因此不適合直接開放。使用 SSH Tunnel 後，只有能登入 Raspberry Pi 的人可以使用。

### 在 Raspberry Pi 啟動 Jupyter

1. 安裝建立虛擬環境（Virtual Environment）需要的套件。

```bash
sudo apt update && sudo apt install -y python3-venv
```

2. 建立虛擬環境。

```bash
python3 -m venv ~/jupyter_env
```

3. 安裝 JupyterLab。

```bash
~/jupyter_env/bin/pip install jupyterlab
```

4. 啟動 JupyterLab。

```bash
~/jupyter_env/bin/jupyter lab --no-browser --ip=127.0.0.1 --port=8888
```

5. 複製畫面上 `http://127.0.0.1:8888/lab?token=` 開頭的完整網址。`token` 是這次使用的登入碼，不要分享給他人。

### 在電腦開啟 Jupyter

1. 在新的終端機建立 SSH Tunnel。

```bash
ssh -N -L 8888:127.0.0.1:8888 pi@192.168.1.100
```

2. 在瀏覽器貼上剛才複製的網址。

**預期結果**：出現 JupyterLab。新增 Notebook 並執行 `import platform; platform.machine()`，在 64 位元的 Raspberry Pi 會顯示 `aarch64`，代表程式在 Raspberry Pi 執行。

### 把長指令存成名稱

1. 在自己的電腦開啟 SSH 設定檔。Windows 位於 `C:\Users\你的帳號\.ssh\config`，Mac 與 Linux 位於 `~/.ssh/config`。
2. 加入下列內容，並修改 IP 與帳號。

```text
Host pi-jupyter
    HostName 192.168.1.100
    User pi
    LocalForward 8888 127.0.0.1:8888
    ExitOnForwardFailure yes
```

3. 儲存後執行下列指令。

```bash
ssh -N pi-jupyter
```

**預期結果**：效果與前面的長指令相同。

> 能使用 SSH 登入的人，也能在 Raspberry Pi 執行指令。多人使用時，請建立各自的帳號，不要共用管理員帳號。

## 自己改改看

Open WebUI 的語音輸入需要安全連線。瀏覽器會把 `localhost` 視為安全位址，因此可用 SSH Tunnel 測試麥克風。

1. 確認 Raspberry Pi 的 Open WebUI 使用 8080。
2. 在電腦執行下列指令。

```bash
ssh -N -L 9000:127.0.0.1:8080 pi@192.168.1.100
```

3. 開啟 `http://localhost:9000`。

**預期結果**：出現 Open WebUI，瀏覽器也能詢問是否允許使用麥克風。

[↑ 回到本章導覽](#02-ssh-tunnel)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `Address already in use` | 電腦的埠號已被使用，將 `-L` 的第一個數字換成 `9001` |
| `channel ... Connection refused` | Raspberry Pi 的服務沒有啟動，或最後一個數字不正確 |
| `ssh: connect to host ... timed out` | 電腦無法連到 Raspberry Pi，先完成[第 01 章](./local_network.md#連線到-raspberry-pi) |
| `Permission denied` | 檢查帳號與密碼 |
| 關閉終端機後無法使用 | SSH Tunnel 需要保持執行，重新執行指令即可 |

## 自我檢核

- 測試網頁只能從 `localhost:9000` 開啟，不能從 Raspberry Pi 的 IP 開啟。
- 能說明 `-L` 中兩個埠號分別屬於哪一台裝置。
- 能在電腦的瀏覽器執行 Raspberry Pi 上的 Python。

[⬅️ 01 認識區域網路](./local_network.md) ｜ [🏠 回總覽](./README.md) ｜ [03 使用 ngrok 暫時分享 ➔](./ngrok_tunnel.md)
