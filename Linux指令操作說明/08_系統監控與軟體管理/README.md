[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 08 系統監控與軟體管理

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ **08 系統監控與軟體管理**

# 08 系統監控與軟體管理

**本章導覽** ｜ [快速檢查系統](#快速檢查系統) ｜ [找出占用資源的程式](#找出占用資源的程式) ｜ [找出占用空間的檔案](#找出占用空間的檔案) ｜ [管理軟體](#管理軟體) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

模型回答突然變慢，可能是記憶體（RAM）不足、CPU 過熱，或 microSD 卡沒有空間。本章會依序檢查系統狀態，找出占用資源的程式，並用 `apt` 管理軟體。

## 快速檢查系統

1. 查看記憶體。

```bash
free -h
```

**預期結果**：`available` 是目前可使用的記憶體。接近 0 時，請改用較小的模型。

2. 查看磁碟空間。

```bash
df -h /
```

**預期結果**：`Use%` 低於 80%。超過 90% 時，請先清理空間。

3. 查看系統負載。

```bash
uptime
```

`load average` 的三個數字，分別是最近 1、5 與 15 分的平均工作量。Raspberry Pi 5 有 4 個 CPU 核心，長時間高於 4 表示工作需要排隊。

4. 查看溫度。

```bash
vcgencmd measure_temp
```

**預期結果**：低於 80°C。超過後，Raspberry Pi 會降低速度保護硬體。

## 找出占用資源的程式

執行中的程式稱為 **程序（Process）**，每個程序都有編號（PID）。

1. 列出使用最多記憶體的程式。

```bash
ps aux --sort=-%mem | head -n 6
```

**預期結果**：第一行是欄位名稱，接著是五個程式。將 `%mem` 換成 `%cpu`，會依 CPU 用量排序。

| 欄位 | 意思 |
| --- | --- |
| `USER` | 執行程式的帳號 |
| `PID` | 程序編號 |
| `%CPU`、`%MEM` | CPU 與記憶體的使用比例 |
| `RSS` | 使用的記憶體，單位是 KB |
| `COMMAND` | 程式名稱 |

2. 持續查看變化。

```bash
top
```

| 按鍵 | 功能 |
| --- | --- |
| `M` | 依記憶體排序，需使用大寫 |
| `P` | 依 CPU 排序，需使用大寫 |
| `1` | 顯示每個 CPU 核心 |
| `q` | 離開 |

`htop` 使用顏色與圖形，較容易閱讀。執行 `sudo apt install -y htop` 即可安裝。

### 結束程式

1. 在背景執行一個大量使用 CPU 的指令。

```bash
yes > /dev/null &
```

2. 用 `top` 找到 `yes`，記下 PID，再按 `q` 離開。
3. 結束程式。將 `12345` 換成剛才的 PID。

```bash
kill 12345
```

**預期結果**：執行 `pgrep yes` 時沒有顯示內容。

`kill` 會讓程式先完成收尾。只有程式沒有反應時，才使用 `kill -9 12345` 強制結束。系統服務請使用 `systemctl stop`。

## 找出占用空間的檔案

`df` 查看整個磁碟，`du` 則計算資料夾大小。

1. 查看家目錄中每個資料夾的大小，並由小到大排序。

```bash
du -h --max-depth=1 ~ | sort -h
```

**預期結果**：最大的資料夾在最下方。

2. 找出大於 100 MB 的檔案。

```bash
find ~ -type f -size +100M -exec ls -lh {} +
```

本專案較常占用空間的內容如下。

| 內容 | 查看用量 | 清理方式 |
| --- | --- | --- |
| Ollama 模型 | `ollama list` | `ollama rm 模型名稱` |
| Docker | `docker system df` | 參考 [Docker 清理空間](../../Docker/Docker常用的指令.md#清理空間) |
| 系統紀錄 | `journalctl --disk-usage` | `sudo journalctl --vacuum-size=200M` |
| 下載的安裝檔 | `du -sh /var/cache/apt` | `sudo apt clean` |

> 不要直接刪除 `/var/lib/docker` 或 `/usr` 中的檔案，可能造成服務與系統無法使用。

[↑ 回到本章導覽](#08-系統監控與軟體管理)

## 管理軟體

1. 更新軟體清單。這一步不會安裝更新。

```bash
sudo apt update
```

2. 搜尋軟體。

```bash
apt search --names-only htop
```

3. 安裝軟體。

```bash
sudo apt install -y htop
```

**預期結果**：執行 `htop` 會顯示系統狀態，按 `q` 離開。

| 想做的事 | 指令 |
| --- | --- |
| 查看說明與版本 | `apt show htop` |
| 更新所有軟體 | `sudo apt full-upgrade` |
| 移除軟體，保留設定 | `sudo apt remove htop` |
| 移除軟體與設定 | `sudo apt purge htop` |
| 移除不再需要的套件 | `sudo apt autoremove` |

執行 `remove`、`purge` 或 `autoremove` 時，請先閱讀要移除的清單，再輸入 `y`。

## 自己改改看

建立 `check-pi` 指令，一次顯示時間、溫度、可用記憶體與磁碟用量。

<details>
<summary>參考答案</summary>

```bash
mkdir -p ~/.local/bin
cat > ~/.local/bin/check-pi << 'EOF'
#!/bin/bash
echo "時間：$(date '+%Y-%m-%d %H:%M')"
echo "溫度：$(vcgencmd measure_temp | cut -d '=' -f 2)"
echo "可用記憶體：$(free -h | awk '/^Mem:/ {print $7}')"
echo "磁碟用量：$(df -h / | awk 'NR==2 {print $5}')"
EOF
chmod u+x ~/.local/bin/check-pi
~/.local/bin/check-pi
```

重新登入後，可以直接輸入 `check-pi`，原因請看[第 06 章](../06_環境變數與PATH/README.md#建立自己的指令)。

</details>

[↑ 回到本章導覽](#08-系統監控與軟體管理)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 程式突然停止，紀錄顯示 `Out of memory` | 記憶體不足，請改用較小的模型或停止其他服務 |
| `No space left on device` | 用 `df -h` 確認，再清理模型、Docker 或系統紀錄 |
| `Could not get lock` | 系統正在自動更新，等待完成後再試一次 |
| `Unable to locate package` | 先執行 `sudo apt update`，再檢查名稱 |
| `kill` 顯示 `Operation not permitted` | 程式屬於其他帳號，確認後再使用 `sudo` |
| 可用空間沒有增加 | 檔案可能仍被程式使用，重新啟動相關服務 |

## 自我檢核

- 能說明 `df` 與 `du` 的差別。
- 能找出使用最多記憶體的程式。
- 能說明 `apt update` 與 `apt full-upgrade` 的差別。

[⬅️ 07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [🏠 回總覽](../README.md) ｜ [安裝 Docker ➔](../../Docker/raspberry安裝docker.md)
