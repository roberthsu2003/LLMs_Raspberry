[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 01 目錄操作

**學習進度** ｜ **01 目錄操作** ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 01 目錄操作

**本章導覽** ｜ [認識路徑](#認識路徑) ｜ [查看與移動](#查看與移動) ｜ [列出需要的內容](#列出需要的內容) ｜ [刪除資料夾](#刪除資料夾) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

下載本專案後，需要進入指定資料夾才能啟動服務。終端機沒有檔案總管可以點選，因此要先知道自己在哪裡、有哪些內容，以及如何移動。

## 認識路徑

路徑就像地址，從最上層的 `/` 開始，逐層寫出資料夾名稱。

| 寫法 | 意思 | 範例 |
| --- | --- | --- |
| `/` | **根目錄**，所有資料夾的最上層 | `cd /` |
| `~` | **家目錄**，自己的個人資料夾 | `/home/amy` |
| `.` | 目前的資料夾 | `ls .` |
| `..` | 上一層資料夾 | `cd ..` |

- **絕對路徑** 從 `/` 或 `~` 開始，在任何位置都指向相同地點，例如 `/home/amy/shop`。
- **相對路徑** 從目前位置開始，例如人在 `/home/amy` 時，可以寫成 `shop`。

### 常見的系統資料夾

| 資料夾 | 存放內容 |
| --- | --- |
| `/home` | 每位使用者的個人資料 |
| `/etc` | 系統與服務的設定檔 |
| `/var` | 經常改變的資料，例如紀錄與 Docker 資料 |
| `/usr/bin` | 系統提供的指令 |
| `/usr/local/bin` | 自己安裝、所有使用者都能使用的指令 |
| `/boot/firmware` | Raspberry Pi 的開機設定 |
| `/tmp` | 暫存檔，重新開機後可能被刪除 |

練習時，請把檔案放在家目錄。這裡不需要管理員權限，也不會影響系統。

## 查看與移動

1. 查看目前位置。

```bash
pwd
```

**預期結果**：顯示家目錄，例如 `/home/amy`。

2. 列出目前的內容。

```bash
ls
```

3. 建立多層資料夾。`-p` 會一併建立中間缺少的資料夾。

```bash
mkdir -p ~/linux-practice/shop/orders
```

4. 進入最內層，並確認位置。

```bash
cd ~/linux-practice/shop/orders
pwd
```

**預期結果**：路徑結尾是 `linux-practice/shop/orders`。

5. 回到上一層。

```bash
cd ..
```

6. 回到剛才的位置。

```bash
cd -
```

**預期結果**：顯示並回到 `orders`。

| 想去的地方 | 指令 |
| --- | --- |
| 上一層 | `cd ..` |
| 上兩層 | `cd ../..` |
| 家目錄 | `cd` 或 `cd ~` |
| 前一個位置 | `cd -` |

## 列出需要的內容

1. 建立練習用的檔案。

```bash
cd ~/linux-practice
touch menu.txt price.txt notes.md .secret
```

2. 比較兩個指令的結果。

```bash
ls
ls -la
```

**預期結果**：第二個指令會多出 `.secret`。檔名以 `.` 開頭時是隱藏檔，常用來存放設定。

3. 只列出 `.txt` 檔案。

```bash
ls *.txt
```

**預期結果**：顯示 `menu.txt` 與 `price.txt`。

| 指令 | 用途 |
| --- | --- |
| `ls -lh` | 用容易閱讀的單位顯示大小 |
| `ls -lt` | 最近修改的排在前面 |
| `ls -d */` | 只列出資料夾 |
| `ls *.txt` | `*` 代表任何文字 |
| `ls note?.txt` | `?` 代表一個字 |

### 用樹狀圖查看

1. 安裝 `tree`。

```bash
sudo apt install -y tree
```

2. 顯示兩層內容。

```bash
tree -L 2 ~/linux-practice
```

**預期結果**：用線條顯示 `shop` 與 `orders` 的上下關係。

## 刪除資料夾

`rmdir` 只能刪除空的資料夾，可以避免誤刪資料。

1. 刪除空資料夾。

```bash
rmdir ~/linux-practice/shop/orders
```

2. 嘗試刪除仍有內容的資料夾。

```bash
rmdir ~/linux-practice
```

**預期結果**：出現 `Directory not empty`，資料沒有被刪除。

刪除有內容的資料夾，請看[第 02 章](../02_檔案操作/README.md#刪除檔案)。

## 自己改改看

在 `~/linux-practice` 建立一個網站專案，包含 `src`、`docs`、`tests`，以及 `assets/images`。試著只用一個指令完成。

<details>
<summary>參考答案</summary>

```bash
mkdir -p ~/linux-practice/website/{src,docs,tests,assets/images}
tree ~/linux-practice/website
```

大括號會展開成多個名稱，逗號後方不可有空白。

</details>

[↑ 回到本章導覽](#01-目錄操作)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `No such file or directory` | 檢查大小寫與目前位置，並用 `Tab` 自動完成名稱 |
| `Permission denied` | 沒有進入該資料夾的權限，請看[第 03 章](../03_權限操作/README.md) |
| `File exists` | 資料夾已經存在，可以直接使用 |
| 資料夾名稱有空白 | 用引號包住，例如 `cd "My Project"` |

## 自我檢核

- 能說明絕對路徑與相對路徑的差別。
- 能從任何位置回到家目錄。
- 能找出隱藏檔。

[🏠 回總覽](../README.md) ｜ [02 檔案操作 ➔](../02_檔案操作/README.md)
