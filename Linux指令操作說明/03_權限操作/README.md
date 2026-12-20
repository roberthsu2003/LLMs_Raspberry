[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 03 權限操作

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ **03 權限操作** ｜ [04 使用者與群組](../04_使用者與群組操作/README.md) ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 03 權限操作

**本章導覽** ｜ [看懂權限](#看懂權限) ｜ [修改權限](#修改權限) ｜ [誰可以刪除檔案](#誰可以刪除檔案) ｜ [修改擁有者](#修改擁有者) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

下載腳本後執行，卻出現 `Permission denied`。Linux 會記錄每個檔案由誰擁有，以及誰可以讀取、修改與執行。看懂權限後，就能只開放需要的部分，不必使用不安全的 `777`。

## 看懂權限

1. 建立練習檔案。

```bash
mkdir -p ~/linux-practice/permission
cd ~/linux-practice/permission
touch demo.txt
```

2. 查看權限。

```bash
ls -l demo.txt
```

**預期結果**：開頭類似 `-rw-r--r--`，後方是擁有者與群組。

![權限分成檔案類型、擁有者、群組與其他人四個部分](../images/permission.svg)

第一個字元是類型，`-` 代表檔案，`d` 代表資料夾。後面每三個字元為一組。

| 文字 | 用在檔案 | 用在資料夾 |
| --- | --- | --- |
| `r` 讀取 | 查看內容 | 列出檔名 |
| `w` 寫入 | 修改內容 | 新增、刪除與重新命名 |
| `x` 執行 | 當作程式執行 | 進入資料夾 |
| `-` | 沒有權限 | 沒有權限 |

## 修改權限

### 使用文字

1. 建立一個腳本。

```bash
cat > hello.sh << 'EOF'
#!/bin/bash
echo "執行成功"
EOF
```

2. 嘗試執行。

```bash
./hello.sh
```

**預期結果**：出現 `Permission denied`，因為還沒有執行權限。

3. 讓自己可以執行。

```bash
chmod u+x hello.sh
```

4. 再次執行。

```bash
./hello.sh
```

**預期結果**：顯示「執行成功」。

| 部分 | 可用文字 |
| --- | --- |
| 對象 | `u` 擁有者、`g` 群組、`o` 其他人、`a` 所有人 |
| 動作 | `+` 加入、`-` 移除、`=` 指定 |
| 權限 | `r`、`w`、`x` |

例如 `chmod go-w demo.txt` 會移除群組與其他人的寫入權限。

### 使用數字

`r` 是 4，`w` 是 2，`x` 是 1，將需要的數字相加。三個數字依序代表擁有者、群組與其他人。

| 數字 | 權限 | 常見用途 |
| --- | --- | --- |
| `600` | `rw-------` | 密碼、`.env`、SSH 私密金鑰（Key） |
| `644` | `rw-r--r--` | 一般檔案 |
| `700` | `rwx------` | 私人資料夾 |
| `755` | `rwxr-xr-x` | 程式與一般資料夾 |

1. 將檔案設為只有自己能讀寫。

```bash
chmod 600 demo.txt
```

2. 確認結果。

```bash
ls -l demo.txt
```

**預期結果**：開頭是 `-rw-------`。

> 不要用 `chmod 777` 解決權限問題。它會讓系統中的所有帳號都能修改檔案，應先找出哪個帳號需要哪種權限。

## 誰可以刪除檔案

檔名記錄在資料夾中，因此刪除檔案要看 **資料夾** 的權限，而不是檔案本身。

1. 建立資料夾與權限完全開放的檔案。

```bash
mkdir box
touch box/open.txt
chmod 777 box/open.txt
```

2. 移除資料夾的寫入權限。

```bash
chmod 555 box
```

3. 嘗試刪除檔案。

```bash
rm box/open.txt
```

**預期結果**：出現 `Permission denied`。檔案雖然是 `777`，資料夾卻不允許修改。

4. 恢復資料夾權限，再刪除一次。

```bash
chmod 755 box
rm box/open.txt
```

**預期結果**：刪除成功，沒有錯誤訊息。

## 修改擁有者

使用 `sudo` 建立的檔案會屬於 root，之後一般帳號無法修改。

1. 用 `sudo` 建立檔案。

```bash
sudo touch root-file.txt
```

2. 查看擁有者。

```bash
ls -l root-file.txt
```

**預期結果**：擁有者與群組都是 `root`。

3. 改成自己的帳號。

```bash
sudo chown "$USER:$USER" root-file.txt
```

冒號左邊是擁有者，右邊是群組。加上 `-R` 會處理整個資料夾，例如 `sudo chown -R "$USER:$USER" ~/my-project`。

> 不要對 `/`、`/etc` 或 `/usr` 使用 `chown -R` 或 `chmod -R`，可能造成無法登入或開機。

## 自己改改看

建立 `private` 資料夾，並在其中放入 `.env`。設定成只有自己能進入資料夾與讀寫檔案。

<details>
<summary>參考答案</summary>

```bash
mkdir private
touch private/.env
chmod 700 private
chmod 600 private/.env
ls -la private
```

資料夾需要 `x` 才能進入，因此使用 `700`，檔案則使用 `600`。

</details>

[↑ 回到本章導覽](#03-權限操作)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 執行腳本出現 `Permission denied` | 執行 `chmod u+x 檔名`，或改用 `bash 檔名` |
| 無法修改自己建立的檔案 | 可能曾使用 `sudo` 建立，用 `ls -l` 查看擁有者 |
| `Operation not permitted` | 修改其他帳號的檔案需要 `sudo` |
| SSH 顯示 `UNPROTECTED PRIVATE KEY FILE` | 執行 `chmod 600 ~/.ssh/id_ed25519` |
| 能看到資料夾，但無法進入 | 資料夾缺少 `x` 權限 |

## 自我檢核

- 能說明 `-rw-r--r--` 的意思。
- 能選出適合 `.env` 與腳本的權限。
- 能說明為什麼 `777` 的檔案仍可能無法刪除。

[⬅️ 02 檔案操作](../02_檔案操作/README.md) ｜ [🏠 回總覽](../README.md) ｜ [04 使用者與群組 ➔](../04_使用者與群組操作/README.md)
