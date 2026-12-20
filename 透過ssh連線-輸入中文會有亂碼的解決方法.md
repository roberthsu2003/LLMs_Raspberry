[🏠 課程總覽](./README.md) › [安裝 Raspberry Pi](./pi安裝流程說明/README.md) › SSH 中文亂碼

# SSH 中文亂碼的解決方法

用 SSH 連到 Raspberry Pi 後，中文檔名變成問號，或輸入中文時出現亂碼，通常是系統與終端機使用不同的文字編碼。讓兩邊都使用 **UTF-8**，就能正常顯示。

## 檢查目前設定

在 Raspberry Pi 執行下列指令。

```bash
locale
```

| 看到的內容 | 原因 | 處理方式 |
| --- | --- | --- |
| `LANG=` 是空白、`C` 或 `POSIX` | 尚未設定中文 | 依照下一節設定 |
| `Cannot set LC_CTYPE` 或 `Cannot set LC_ALL` | 指定的語系尚未產生 | 依照下一節設定 |
| `LANG=zh_TW.UTF-8`，仍有亂碼 | 電腦的終端機設定不同 | [檢查電腦的終端機](#檢查電腦的終端機) |

## 設定 Raspberry Pi

1. 產生並使用繁體中文語系。

```bash
sudo raspi-config nonint do_change_locale zh_TW.UTF-8
```

2. 執行 `exit` 離開，再重新使用 SSH 連線。
3. 確認設定。

```bash
locale
```

**預期結果**：顯示 `LANG=zh_TW.UTF-8`，而且沒有 `Cannot set`。

4. 測試中文檔名。

```bash
touch 測試檔案.txt && ls 測試檔案.txt
```

**預期結果**：顯示 `測試檔案.txt`。完成後執行 `rm 測試檔案.txt`。

<details>
<summary>不使用 raspi-config 的設定方式</summary>

1. 執行 `sudo nano /etc/locale.gen`，找到 `# zh_TW.UTF-8 UTF-8`，刪除開頭的 `#` 與空白。
2. 產生語系。

```bash
sudo locale-gen
```

3. 設為預設語系。

```bash
sudo update-locale LANG=zh_TW.UTF-8
```

4. 重新連線。

只需要設定 `LANG`。不要在 `/etc/default/locale` 加入 `LC_ALL`，它會強制覆蓋其他語系設定，Debian 不建議長期使用。

</details>

## 檢查電腦的終端機

| 使用的軟體 | 設定方式 |
| --- | --- |
| macOS 終端機 | **設定** → **描述檔** → **進階**，將文字編碼改成 **Unicode（UTF-8）** |
| Windows Terminal | 預設使用 UTF-8，不需要調整 |
| PuTTY | **Window** → **Translation**，將 **Remote character set** 改成 **UTF-8** |

macOS 仍然出現 `Cannot set LC_CTYPE` 時，請在終端機設定的同一頁，取消勾選 **啟動時設定語系環境變數**，再開啟新的視窗連線。

[🏠 回安裝 Raspberry Pi](./pi安裝流程說明/README.md)
