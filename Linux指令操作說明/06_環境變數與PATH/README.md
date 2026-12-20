[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 06 環境變數與 PATH

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ **06 環境變數與 PATH** ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 06 環境變數與 PATH

**本章導覽** ｜ [查看與設定](#查看與設定) ｜ [認識 PATH](#認識-path) ｜ [建立自己的指令](#建立自己的指令) ｜ [選擇設定位置](#選擇設定位置) ｜ [提供設定給系統服務](#提供設定給系統服務) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

同一個程式在自己的電腦使用測試資料庫，放到 Raspberry Pi 則使用正式資料庫。**環境變數（Environment Variable）** 把這些設定放在程式外，不必為了不同環境修改程式碼。

## 查看與設定

1. 查看家目錄與使用者名稱。

```bash
echo "$HOME"
echo "$USER"
```

2. 建立一般變數，再從另一個程式讀取。

```bash
SHOP_NAME="小明咖啡"
bash -c 'echo "店名：$SHOP_NAME"'
```

**預期結果**：只顯示「店名：」，因為新程式讀不到一般變數。

3. 使用 `export`，再試一次。

```bash
export SHOP_NAME="小明咖啡"
bash -c 'echo "店名：$SHOP_NAME"'
```

**預期結果**：顯示「店名：小明咖啡」。

`=` 兩側不可有空白。這個設定只在目前的終端機有效，關閉視窗後就會消失。

| 想做的事 | 指令 |
| --- | --- |
| 列出所有環境變數 | `env` |
| 查看一個變數 | `printenv SHOP_NAME` |
| 只提供給一個指令 | `SHOP_NAME="台中店" bash -c 'echo "$SHOP_NAME"'` |
| 刪除變數 | `unset SHOP_NAME` |

## 認識 PATH

輸入 `ls` 時，系統會依照 `PATH` 中的資料夾順序尋找程式，執行第一個找到的結果。

1. 查看 `PATH`。每個資料夾用 `:` 分開。

```bash
echo "$PATH"
```

2. 查看指令的位置。

```bash
command -v tail
```

**預期結果**：顯示 `/usr/bin/tail`。

所有資料夾都找不到時，就會出現 `command not found`。

## 建立自己的指令

1. 建立個人程式資料夾。

```bash
mkdir -p ~/.local/bin
```

2. 建立程式。

```bash
cat > ~/.local/bin/pi-status << 'EOF'
#!/bin/bash
echo "主機：$(hostname)"
echo "時間：$(date '+%Y-%m-%d %H:%M')"
echo "空間：$(df -h / | awk 'NR==2 {print $4}') 可用"
EOF
```

3. 加上執行權限。

```bash
chmod u+x ~/.local/bin/pi-status
```

4. 執行 `exit`，再重新登入。Raspberry Pi OS 登入時，會自動將 `~/.local/bin` 加入 `PATH`。
5. 在任何位置執行。

```bash
pi-status
```

**預期結果**：顯示主機名稱、時間與剩餘空間。

所有使用者都需要的程式，可以放在 `/usr/local/bin`。

### 加入其他資料夾

1. 開啟設定檔。

```bash
nano ~/.bashrc
```

2. 在最後加入一行。

```bash
export PATH="$PATH:$HOME/my-tools"
```

3. 重新讀取設定。

```bash
source ~/.bashrc
```

**預期結果**：`echo "$PATH"` 的最後出現 `my-tools`。

> 不可漏寫 `$PATH:`，否則會失去原有的路徑，連 `ls` 都無法使用。發生時請執行 `export PATH=/usr/local/bin:/usr/bin:/bin`，再修正設定檔。

## 選擇設定位置

![終端機讀取使用者設定，系統服務讀取自己的設定檔](../images/env-scope.svg)

| 設定位置 | 誰可以使用 | 適合用途 |
| --- | --- | --- |
| `export` | 目前的終端機 | 暫時測試 |
| `~/.bashrc` | 自己開啟的終端機 | 個人工具與捷徑 |
| `/etc/environment` | 所有登入的使用者 | 共用的簡單設定 |
| systemd 的 `EnvironmentFile` | 指定的服務 | 服務的網址、密碼與金鑰（Key） |
| Compose 的 `.env` | Compose 專案 | [Docker 服務](../../Docker/DockerCompose.md)的設定 |

`/etc/environment` 只能寫 `名稱=值`，不能使用 `export` 或 `$PATH`，修改後要重新登入。

[↑ 回到本章導覽](#06-環境變數與-path)

## 提供設定給系統服務

服務由 systemd 啟動，不會讀取終端機的 `export` 或 `~/.bashrc`。

1. 建立設定資料夾與檔案。

```bash
sudo mkdir -p /etc/shop-demo
sudo nano /etc/shop-demo/shop.env
```

```ini
SHOP_NAME=小明咖啡
API_KEY=please-change-me
```

2. 只允許管理員讀取。

```bash
sudo chmod 600 /etc/shop-demo/shop.env
```

3. 建立程式。

```bash
sudo nano /usr/local/bin/shop-demo.sh
```

```bash
#!/bin/bash
echo "店名：${SHOP_NAME:-尚未設定}"
if [ -n "$API_KEY" ]; then
  echo "已讀取 API 金鑰"
else
  echo "沒有 API 金鑰"
fi
```

4. 設定權限。

```bash
sudo chmod 755 /usr/local/bin/shop-demo.sh
```

5. 建立服務。

```bash
sudo nano /etc/systemd/system/shop-demo.service
```

```ini
[Unit]
Description=環境變數練習

[Service]
Type=oneshot
EnvironmentFile=/etc/shop-demo/shop.env
ExecStart=/usr/local/bin/shop-demo.sh
DynamicUser=yes
```

`Type=oneshot` 表示執行一次後就結束。

6. 啟動服務。

```bash
sudo systemctl daemon-reload
sudo systemctl start shop-demo.service
```

7. 查看結果。

```bash
sudo journalctl -u shop-demo.service -n 10 --no-pager
```

**預期結果**：顯示「店名：小明咖啡」與「已讀取 API 金鑰」。

> 不要將密碼寫在 `.service` 的 `Environment=`，其他帳號可以用 `systemctl show` 看到。程式也不應在紀錄中輸出金鑰。

### 清除練習資料

```bash
sudo rm /etc/systemd/system/shop-demo.service /usr/local/bin/shop-demo.sh
sudo rm -r /etc/shop-demo
sudo systemctl daemon-reload
```

## 自己改改看

在 `~/.bashrc` 加入一個捷徑，輸入 `ll` 就能執行 `ls -lah`。

<details>
<summary>參考答案</summary>

在 `~/.bashrc` 最後加入下列內容，再執行 `source ~/.bashrc`。

```bash
alias ll='ls -lah'
```

`alias` 只適合在終端機使用，腳本與系統服務不會讀取。

</details>

[↑ 回到本章導覽](#06-環境變數與-path)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `command not found` | 用 `echo "$PATH"` 檢查路徑，並確認檔案有執行權限 |
| 開啟新視窗後設定消失 | 只使用了 `export`，請加入 `~/.bashrc` |
| 使用 `sudo` 時找不到自己的指令 | `sudo` 使用不同的 `PATH`，請輸入完整路徑 |
| 服務讀不到設定 | 使用 `EnvironmentFile`，並重新啟動服務 |
| 服務顯示 `Failed to load environment files` | 檢查檔案路徑是否正確 |

## 自我檢核

- 能說明 `export` 的作用。
- 能在任何位置執行自己的 `pi-status`。
- 能說明服務為什麼讀不到 `~/.bashrc`。

[⬅️ 05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [🏠 回總覽](../README.md) ｜ [07 文字處理與搜尋 ➔](../07_文字處理與搜尋工具/README.md)
