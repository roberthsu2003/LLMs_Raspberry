[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 02 檔案操作

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ **02 檔案操作** ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 02 檔案操作

**本章導覽** ｜ [建立與寫入檔案](#建立與寫入檔案) ｜ [使用 nano 編輯](#使用-nano-編輯) ｜ [複製與備份](#複製與備份) ｜ [搬移與重新命名](#搬移與重新命名) ｜ [查看較長的檔案](#查看較長的檔案) ｜ [刪除檔案](#刪除檔案) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

修改服務的設定前，應該先複製一份。輸入錯誤時，就能立即還原。本章會建立、查看、備份、搬移與刪除檔案，並使用文字編輯器修改內容。

## 建立與寫入檔案

1. 建立練習資料夾並進入。

```bash
mkdir -p ~/linux-practice/files
cd ~/linux-practice/files
```

2. 寫入一行文字。

```bash
echo "拿鐵 120" > menu.txt
```

3. 在最後加入一行。

```bash
echo "美式 80" >> menu.txt
```

4. 查看內容。

```bash
cat menu.txt
```

**預期結果**：顯示「拿鐵 120」與「美式 80」兩行。

| 符號 | 作用 |
| --- | --- |
| `>` | 寫入檔案，**原有內容會消失** |
| `>>` | 加在檔案最後，保留原有內容 |

### 一次寫入多行

```bash
cat > shop.txt << 'EOF'
店名：小明咖啡
地址：台北市
營業時間：08:00-20:00
EOF
```

兩個 `EOF` 之間的文字都會寫入檔案。最後的 `EOF` 必須單獨一行，前後不可有空白。

## 使用 nano 編輯

1. 開啟檔案。

```bash
nano menu.txt
```

2. 移到最後，加入 `紅茶 50`。
3. 按 `Ctrl + O`，再按 Enter 儲存。
4. 按 `Ctrl + X` 離開。

**預期結果**：執行 `cat menu.txt` 會看到三行內容。

| 按鍵 | 功能 |
| --- | --- |
| `Ctrl + O` | 儲存 |
| `Ctrl + X` | 離開，尚未儲存時會詢問 |
| `Ctrl + W` | 搜尋文字 |
| `Ctrl + K` | 剪下一整行 |
| `Ctrl + U` | 貼上 |

<details>
<summary>不小心進入 vim，無法離開</summary>

先按 `Esc`，輸入 `:q!`，再按 Enter。這會離開並放棄修改。

</details>

## 複製與備份

1. 修改設定前，先建立備份。

```bash
cp menu.txt menu.txt.bak
```

2. 模擬寫錯內容。

```bash
echo "內容不見了" > menu.txt
```

3. 從備份還原。

```bash
cp menu.txt.bak menu.txt
```

4. 確認內容。

```bash
cat menu.txt
```

**預期結果**：三種飲料都恢復了。

複製整個資料夾時，需要加上 `-r`。

```bash
mkdir backup
cp menu.txt shop.txt backup/
cp -r backup backup-copy
```

## 搬移與重新命名

`mv` 會搬移檔案，也用來重新命名。

| 想做的事 | 指令 |
| --- | --- |
| 重新命名 | `mv shop.txt info.txt` |
| 搬到資料夾 | `mv info.txt backup/` |
| 搬移並重新命名 | `mv menu.txt.bak backup/menu-old.txt` |

依序執行上表的指令，再查看結果。

```bash
ls backup
```

**預期結果**：顯示 `info.txt`、`menu-old.txt`、`menu.txt` 與 `shop.txt`。

> `cp` 與 `mv` 會直接取代相同名稱的檔案，不會詢問。加上 `-i` 可以先確認，例如 `cp -i`。

## 查看較長的檔案

1. 建立有 100 行的檔案。

```bash
seq 1 100 > numbers.txt
```

2. 查看最後五行。

```bash
tail -n 5 numbers.txt
```

**預期結果**：顯示 96 到 100。

| 想做的事 | 指令 |
| --- | --- |
| 逐頁閱讀 | `less numbers.txt`，空白鍵翻頁，`/` 搜尋，`q` 離開 |
| 查看開頭 | `head -n 5 numbers.txt` |
| 查看結尾 | `tail -n 5 numbers.txt` |
| 持續顯示新增內容 | `tail -f app.log`，`Ctrl + C` 停止 |

## 刪除檔案

> Linux 指令刪除的檔案 **不會進入資源回收筒**。執行前，先用 `ls` 確認目標。

1. 刪除前先詢問。

```bash
rm -i numbers.txt
```

輸入 `y` 確認，輸入 `n` 取消。

2. 先查看要刪除的資料夾。

```bash
ls backup-copy
```

3. 刪除資料夾與其中的內容。

```bash
rm -r backup-copy
```

**預期結果**：執行 `ls` 時，已看不到 `backup-copy`。

`rm -rf` 會略過所有確認。路徑多一個空白，就可能刪除錯誤的資料，例如 `rm -rf ~ /old` 會刪除整個家目錄。請避免和 `sudo` 或 `*` 一起使用。

## 自己改改看

建立今天的備份檔，檔名包含日期，例如 `menu-20260115.txt`。

<details>
<summary>參考答案</summary>

```bash
cp menu.txt "backup/menu-$(date +%Y%m%d).txt"
ls backup
```

`$( )` 會先執行裡面的指令，再把結果放入檔名。

</details>

[↑ 回到本章導覽](#02-檔案操作)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `omitting directory` | 複製資料夾時要加上 `-r` |
| `Is a directory` | 刪除資料夾時使用 `rm -r` 或 `rmdir` |
| 檔案變成空白 | 可能將 `>>` 輸入成 `>`，請從備份還原 |
| 輸入 `EOF` 後仍然無法結束 | 確認 `EOF` 前後沒有空白，或按 `Ctrl + C` 重新輸入 |
| nano 顯示 `File is unwritable` | 沒有寫入權限。系統設定檔要使用 `sudo nano` |

## 自我檢核

- 能說明 `>` 與 `>>` 的差別。
- 修改設定前，能先備份並從備份還原。
- 能說明刪除資料夾前要先確認什麼。

[⬅️ 01 目錄操作](../01_目錄操作/README.md) ｜ [🏠 回總覽](../README.md) ｜ [03 權限操作 ➔](../03_權限操作/README.md)
