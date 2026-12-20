[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 07 文字處理與搜尋

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ **07 文字處理與搜尋** ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 07 文字處理與搜尋

**本章導覽** ｜ [準備練習資料](#準備練習資料) ｜ [使用 grep 搜尋內容](#使用-grep-搜尋內容) ｜ [使用 find 尋找檔案](#使用-find-尋找檔案) ｜ [使用管道串接指令](#使用管道串接指令) ｜ [搜尋服務的紀錄](#搜尋服務的紀錄) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

Open WebUI 無法使用時，紀錄可能有數千行。逐行閱讀太慢，可以用 `grep` 找出錯誤，再用 `find` 找到相關檔案。將多個工具串接起來，就能快速縮小範圍。

## 準備練習資料

1. 建立資料夾。

```bash
mkdir -p ~/linux-practice/search/logs
cd ~/linux-practice/search
```

2. 建立咖啡店訂單系統的紀錄。

```bash
cat > logs/shop.log << 'EOF'
2026-01-15 09:00:00 INFO 系統啟動
2026-01-15 09:05:12 ERROR 資料庫連線失敗
2026-01-15 09:05:20 INFO 重新連線成功
2026-01-15 09:30:45 WARNING 牛奶庫存不足
2026-01-15 10:12:08 ERROR 付款逾時
2026-01-15 10:15:33 INFO 訂單 1024 已完成
2026-01-15 11:02:19 ERROR 付款逾時
EOF
```

3. 建立其他檔案。

```bash
touch notes.txt old.tmp cache.tmp
```

## 使用 grep 搜尋內容

1. 找出所有錯誤。

```bash
grep "ERROR" logs/shop.log
```

**預期結果**：顯示三行錯誤。

2. 加上行號。

```bash
grep -n "ERROR" logs/shop.log
```

**預期結果**：行號是 2、5 與 7。

3. 找出錯誤或警告。

```bash
grep -E "ERROR|WARNING" logs/shop.log
```

**預期結果**：顯示四行。

| 選項 | 用途 | 範例 |
| --- | --- | --- |
| `-i` | 不區分大小寫 | `grep -i "error" logs/shop.log` |
| `-n` | 顯示行號 | `grep -n "付款" logs/shop.log` |
| `-v` | 排除符合的內容 | `grep -v "INFO" logs/shop.log` |
| `-c` | 計算行數 | `grep -c "ERROR" logs/shop.log` |
| `-r` | 搜尋整個資料夾 | `grep -rn "付款" logs` |
| `-C 1` | 一併顯示前後各一行 | `grep -C 1 "資料庫" logs/shop.log` |

`^` 代表一行的開頭，`$` 代表結尾。例如 `grep "失敗$" logs/shop.log` 會找出以「失敗」結尾的內容。

## 使用 find 尋找檔案

`grep` 搜尋檔案 **內容**，`find` 則依照檔名、大小或時間尋找檔案。

1. 找出所有 `.log` 檔案。

```bash
find . -name "*.log"
```

**預期結果**：顯示 `./logs/shop.log`。檔名樣式要加上引號。

| 條件 | 用途 | 範例 |
| --- | --- | --- |
| `-iname` | 不區分大小寫 | `find . -iname "*.TXT"` |
| `-type f`、`-type d` | 只找檔案、只找資料夾 | `find . -type d` |
| `-size +100M` | 大於 100 MB | `find ~ -type f -size +100M` |
| `-mtime -7` | 最近 7 天內修改 | `find ~ -type f -mtime -7` |
| `-empty` | 空的檔案 | `find . -type f -empty` |

### 安全刪除找到的檔案

1. 先列出要刪除的檔案。

```bash
find . -type f -name "*.tmp"
```

**預期結果**：只有 `old.tmp` 與 `cache.tmp`。

2. 確認清單正確後，在 **相同條件的最後** 加上 `-delete`。

```bash
find . -type f -name "*.tmp" -delete
```

> `-delete` 必須放在最後。放在條件前面會刪除所有內容。

## 使用管道串接指令

**管道（Pipe）** 使用 `|`，將左邊的結果交給右邊處理。

![紀錄經過 grep 篩選、cut 取出文字、sort 排序，再由 uniq 計算次數](../images/pipeline.svg)

1. 計算錯誤數量。

```bash
grep "ERROR" logs/shop.log | wc -l
```

**預期結果**：顯示 3。

2. 統計每種錯誤的次數。

```bash
grep "ERROR" logs/shop.log | cut -d ' ' -f 4- | sort | uniq -c | sort -nr
```

**預期結果**：「付款逾時」是 2 次，「資料庫連線失敗」是 1 次。

| 工具 | 用途 |
| --- | --- |
| `cut -d ' ' -f 4-` | 用空白分隔，保留第 4 欄之後的內容 |
| `sort` | 排序，`-n` 依照數字，`-r` 由大到小 |
| `uniq -c` | 合併 **相鄰** 的相同內容並計算次數，因此要先排序 |
| `wc -l` | 計算行數 |
| `head`、`tail` | 只顯示開頭或結尾 |

3. 將結果存成檔案，同時顯示在畫面上。

```bash
grep "ERROR" logs/shop.log | tee errors.txt
```

## 搜尋服務的紀錄

以下指令可以檢查本專案的服務。

| 服務 | 指令 |
| --- | --- |
| Ollama | `sudo journalctl -u ollama --since today --no-pager \| grep -i "error"` |
| Open WebUI | `docker logs open-webui 2>&1 \| grep -i "error" \| tail -n 20` |

`2>&1` 會將錯誤訊息一併交給 `grep`。沒有顯示任何內容，表示沒有找到符合的文字。

## 自己改改看

找出上午 10 點之後的錯誤，並只顯示時間與訊息。

<details>
<summary>參考答案</summary>

```bash
grep -E " 1[0-9]:.* ERROR " logs/shop.log | cut -d ' ' -f 2,4-
```

`1[0-9]` 代表 10 到 19 點。結果會顯示 `10:12:08 付款逾時` 與 `11:02:19 付款逾時`。

</details>

[↑ 回到本章導覽](#07-文字處理與搜尋)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `grep` 沒有顯示內容 | 檢查大小寫，或加上 `-i` |
| `grep` 停住不動 | 可能忘記輸入檔名，按 `Ctrl + C` 重新輸入 |
| `find` 出現許多 `Permission denied` | 縮小搜尋範圍，或在最後加上 `2>/dev/null` 隱藏錯誤 |
| `uniq -c` 仍有重複內容 | 先用 `sort` 排序 |

## 自我檢核

- 能說明 `grep` 與 `find` 的差別。
- 能統計紀錄中每種錯誤的次數。
- 使用 `-delete` 前，會先列出檔案確認。

[⬅️ 06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [🏠 回總覽](../README.md) ｜ [08 系統監控與軟體管理 ➔](../08_系統監控與軟體管理/README.md)
