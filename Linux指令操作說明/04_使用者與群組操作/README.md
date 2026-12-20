[課程總覽](../../README.md) › [Linux 指令操作](../README.md) › 04 使用者與群組

**學習進度** ｜ [01 目錄操作](../01_目錄操作/README.md) ｜ [02 檔案操作](../02_檔案操作/README.md) ｜ [03 權限操作](../03_權限操作/README.md) ｜ **04 使用者與群組** ｜ [05 程式執行與系統服務](../05_程式執行模式與系統服務/README.md) ｜ [06 環境變數與 PATH](../06_環境變數與PATH/README.md) ｜ [07 文字處理與搜尋](../07_文字處理與搜尋工具/README.md) ｜ [08 系統監控與軟體管理](../08_系統監控與軟體管理/README.md)

# 04 使用者與群組

**本章導覽** ｜ [查看目前的身分](#查看目前的身分) ｜ [使用 sudo](#使用-sudo) ｜ [建立帳號](#建立帳號) ｜ [使用群組共用資料夾](#使用群組共用資料夾) ｜ [清除練習資料](#清除練習資料) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

家人或同事也要使用同一台 Raspberry Pi 時，不應共用密碼。每個人使用自己的帳號，再用 **群組（Group）** 決定可以共用哪些資料，就能分開管理。

本章會建立測試帳號 `alice`，最後再完整刪除。

## 查看目前的身分

1. 查看帳號名稱。

```bash
whoami
```

2. 查看所屬群組。

```bash
id
```

**預期結果**：顯示帳號編號（UID）、主要群組（GID）與所有群組，通常包含 `sudo`。

| 名詞 | 說明 |
| --- | --- |
| **使用者（User）** | 登入系統的帳號 |
| **群組（Group）** | 一群使用者，可以一起設定權限 |
| **root** | 系統管理員，可以修改所有內容 |
| `sudo` | 以管理員身分執行 **一個** 指令 |

## 使用 sudo

1. 比較兩個指令的結果。

```bash
whoami
sudo whoami
```

**預期結果**：第一個是自己的帳號，第二個是 `root`。

系統詢問密碼時，請輸入 **自己的** 密碼。只有安裝軟體、修改系統設定或管理服務時才需要 `sudo`，在家目錄操作時不需要。

只有 `sudo` 群組的成員可以使用這個指令。

## 建立帳號

1. 建立 `alice`，依提示設定密碼。其他資料可以直接按 Enter 略過。

```bash
sudo adduser alice
```

2. 確認帳號與群組。

```bash
id alice
```

3. 切換成 `alice`。

```bash
sudo -iu alice
```

4. 確認身分與位置。

```bash
whoami
pwd
```

**預期結果**：顯示 `alice` 與 `/home/alice`。

5. 回到自己的帳號。

```bash
exit
```

知道對方的密碼時，也可以使用 `su - alice` 切換。

## 使用群組共用資料夾

讓 `developers` 的成員都能使用 `/srv/shared`，其他帳號則無法進入。

1. 建立群組。

```bash
sudo groupadd developers
```

2. 將自己與 `alice` 加入。

```bash
sudo usermod -aG developers "$USER"
sudo usermod -aG developers alice
```

> `-a` 不可省略。只使用 `-G` 會讓帳號離開其他群組，可能因此失去 `sudo` 權限。

3. 建立共用資料夾，並將群組設為 `developers`。

```bash
sudo mkdir -p /srv/shared
sudo chown root:developers /srv/shared
```

4. 設定權限。

```bash
sudo chmod 2770 /srv/shared
```

5. 查看結果。

```bash
ls -ld /srv/shared
```

**預期結果**：開頭是 `drwxrws---`。

`770` 讓擁有者與群組可以使用。最前面的 `2` 稱為 **SGID**，會讓新檔案自動屬於 `developers`。

6. 用 `alice` 建立檔案。

```bash
sudo -iu alice bash -c 'echo "會議紀錄" > /srv/shared/meeting.txt'
```

7. 查看檔案的群組。

```bash
sudo ls -l /srv/shared
```

**預期結果**：`meeting.txt` 的擁有者是 `alice`，群組是 `developers`。

8. 執行 `exit` 並重新登入，讓自己的新群組生效。
9. 讀取檔案。

```bash
cat /srv/shared/meeting.txt
```

**預期結果**：不使用 `sudo` 也能顯示「會議紀錄」。

檔案權限顯示 `rw-r--r--` 時，其他成員只能讀取。需要一起修改時，由檔案擁有者執行 `chmod g+w 檔名`。

## 清除練習資料

1. 確認資料夾中只有練習檔案。

```bash
sudo ls -la /srv/shared
```

2. 刪除共用資料夾。

```bash
sudo rm -r /srv/shared
```

3. 刪除測試帳號與它的家目錄。

```bash
sudo deluser --remove-home alice
```

4. 刪除群組。

```bash
sudo groupdel developers
```

5. 確認帳號已刪除。

```bash
id alice
```

**預期結果**：顯示 `no such user`。

## 自己改改看

重新建立測試帳號，讓它也能使用 `sudo`，再從這個帳號執行 `sudo whoami`。完成後刪除帳號。

<details>
<summary>參考答案</summary>

```bash
sudo adduser alice
sudo usermod -aG sudo alice
sudo -iu alice
```

切換後執行 `sudo whoami`，輸入 `alice` 的密碼，會顯示 `root`。接著輸入 `exit`，再執行 `sudo deluser --remove-home alice`。

能使用 `sudo` 的帳號可以控制整個系統，請只提供給可信任的人。

</details>

[↑ 回到本章導覽](#04-使用者與群組)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `is not in the sudoers file` | 帳號不屬於 `sudo` 群組，請由管理員執行 `sudo usermod -aG sudo 帳號` |
| 加入群組後沒有作用 | 必須重新登入，再用 `id` 確認 |
| 加入群組後失去 `sudo` | 可能漏寫 `-a`，請用另一個管理員帳號重新加入 |
| `user alice is currently used by process` | `alice` 還在登入，請先結束它的連線 |
| `su: Authentication failure` | 密碼錯誤，或該帳號沒有設定密碼 |

## 自我檢核

- 能說明使用 `sudo` 時要輸入誰的密碼。
- 能說明 `usermod -aG` 中 `-a` 的用途。
- 已刪除測試帳號、群組與資料夾。

[⬅️ 03 權限操作](../03_權限操作/README.md) ｜ [🏠 回總覽](../README.md) ｜ [05 程式執行與系統服務 ➔](../05_程式執行模式與系統服務/README.md)
