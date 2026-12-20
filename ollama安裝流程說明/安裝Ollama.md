[課程總覽](../README.md) › [Ollama 總覽](./README.md) › 01 安裝 Ollama

**學習進度** ｜ **01 安裝 Ollama** ｜ [02 選擇與管理模型](./選擇與管理模型.md) ｜ [03 開放其他裝置連線](./開放其他裝置連線.md) ｜ [04 建立自訂模型](./建立自訂模型.md)

# 01 安裝 Ollama

**本章導覽** ｜ [在 Raspberry Pi 或 Linux 安裝](#在-raspberry-pi-或-linux-安裝) ｜ [執行第一個模型](#執行第一個模型) ｜ [更新與移除](#更新與移除) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

第一次安裝時，先用小型模型確認 Ollama 能正常執行，再下載較大的模型。這樣發生問題時，較容易分辨是安裝問題還是記憶體不足。

## 在 Raspberry Pi 或 Linux 安裝

1. 確認系統是 64 位元。

```bash
uname -m
```

Raspberry Pi 應顯示 `aarch64`，一般 Linux 電腦通常顯示 `x86_64`。

2. 查看剩餘的儲存空間。

```bash
df -h /
```

3. 安裝需要的工具。

```bash
sudo apt update && sudo apt install -y curl zstd
```

4. 執行官方安裝程式。

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

5. 確認服務正在執行。

```bash
systemctl status ollama --no-pager
```

**預期結果**：看到 `active (running)`。Ollama 會在每次開機時自動啟動。

> `curl ... | sh` 會立即執行下載的程式，只應使用在可信任的官方網址。想先查看內容，可在瀏覽器開啟 `https://ollama.com/install.sh`。

<details>
<summary>在 macOS 或 Windows 安裝</summary>

### macOS

需要 macOS 14 以上版本。

1. 在 [Ollama 下載頁](https://ollama.com/download/mac)下載安裝檔。
2. 開啟安裝檔，將 Ollama 拖曳到「應用程式」。
3. 開啟 Ollama，依畫面完成設定。

### Windows

需要 Windows 10 22H2 以上版本，不需要系統管理員權限。

1. 在 [Ollama 下載頁](https://ollama.com/download/windows)下載安裝檔。
2. 執行安裝檔並完成設定。
3. 開啟新的 PowerShell。

安裝後，Ollama 會在背景執行。下一節的指令在三種系統都能使用。

</details>

## 執行第一個模型

1. 確認版本。

```bash
ollama --version
```

2. 下載並執行模型。

```bash
ollama run gemma3:1b
```

3. 出現 `>>>` 後，輸入下列內容。

```text
請用繁體中文列出三個整理桌面檔案的方法。
```

**預期結果**：模型逐字顯示回答。第一次需要下載，之後會直接啟動。

在對話中可以使用下列指令。

| 指令 | 用途 |
| --- | --- |
| `/bye` | 離開對話 |
| `/clear` | 清除目前的對話，開始新的主題 |
| `/?` | 查看其他指令 |

需要一次輸入多行時，在開頭與結尾加上 `"""`。

## 更新與移除

更新 Ollama 時，重新執行安裝指令即可，已下載的模型會保留。

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

<details>
<summary>從 Raspberry Pi 完全移除 Ollama</summary>

> 最後一個步驟會刪除所有下載的模型。

1. 停止並取消自動啟動。

```bash
sudo systemctl disable --now ollama
```

2. 移除服務設定與程式。

```bash
sudo rm -r /etc/systemd/system/ollama.service /usr/local/bin/ollama /usr/local/lib/ollama
```

3. 若曾修改服務設定，也移除設定資料夾。

```bash
sudo rm -rf /etc/systemd/system/ollama.service.d
```

4. 刪除模型。

```bash
sudo rm -r /usr/share/ollama
```

</details>

[↑ 回到本章導覽](#01-安裝-ollama)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `This version requires zstd` | 執行 `sudo apt install -y zstd`，再重新安裝 |
| `could not connect to a running Ollama instance` | 執行 `sudo systemctl start ollama`，macOS 與 Windows 則開啟 Ollama 應用程式 |
| `ollama: command not found` | 關閉終端機後重新開啟。仍無法使用時，重新執行安裝程式 |
| 安裝後服務無法啟動 | 執行 `journalctl -u ollama -n 50 --no-pager` 查看原因 |
| 中文顯示為亂碼 | 參考 [SSH 中文亂碼的解決方法](../透過ssh連線-輸入中文會有亂碼的解決方法.md) |

## 自我檢核

- `systemctl status ollama` 顯示 `active (running)`。
- 能使用 `gemma3:1b` 取得回答，並用 `/bye` 離開。
- 重新開機後，不必手動啟動 Ollama。

[🏠 回總覽](./README.md) ｜ [02 選擇與管理模型 ➔](./選擇與管理模型.md)
