[課程總覽](../README.md) › [Open WebUI 總覽](./README.md) › 01 安裝 Open WebUI

**學習進度** ｜ **01 安裝 Open WebUI** ｜ [02 基本設定](./OpenWebUI操作說明.md) ｜ [03 模型連線與操作](./模型操作/README.md) ｜ [04 遊樂場](./遊樂場.md) ｜ [05 檢索增強生成（RAG）](./檢索增強生成_RAG.md) ｜ [06 跨語言的嵌入模型](./跨語言的embedding模型.md) ｜ [07 工具](./工具.md) ｜ [08 技能](./技能/README.md)

# 01 安裝 Open WebUI

**本章導覽** ｜ [開始前準備](#開始前準備) ｜ [選擇安裝方式](#選擇安裝方式) ｜ [方式一：Raspberry Pi](#方式一raspberry-pi) ｜ [方式二：Windows 與 Mac](#方式二windows-與-mac) ｜ [建立管理員帳號](#建立管理員帳號) ｜ [更新與日常管理](#更新與日常管理) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

只想先試用 Open WebUI，不打算編輯設定檔時，可以用一個 `docker run` 指令完成安裝。需要公開網址、加入其他服務，或希望日後容易修改設定時，請改用 [Docker Compose](../Docker_compose快速部署open-webui/README.md)。

## 開始前準備

- Raspberry Pi 已[安裝 Docker](../Docker/raspberry安裝docker.md)；Windows 與 Mac 已安裝並開啟 Docker Desktop。
- 同一台電腦已[安裝 Ollama](../ollama安裝流程說明/README.md)，並至少下載一個模型。

在終端機執行 `ollama list`。**預期結果**：清單中至少有一個模型。

## 選擇安裝方式

Open WebUI 在 **容器（Container）** 中執行，Ollama 則直接裝在電腦上。安裝方式的差別，是容器用哪個網址找到 Ollama。

![主機網路使用 127.0.0.1 連到 Ollama，橋接網路使用 host.docker.internal](./images/install-network.svg)

| 你的電腦 | 使用方式 | Ollama 網址 |
| --- | --- | --- |
| Raspberry Pi | [方式一：主機網路](#方式一raspberry-pi) | `http://127.0.0.1:11434` |
| Windows、Mac | [方式二：Docker Desktop](#方式二windows-與-mac) | `http://host.docker.internal:11434` |

以下指令都會把帳號、對話與設定存放在名為 `open-webui` 的 Volume。重新建立容器時，資料仍會保留。

## 方式一：Raspberry Pi

主機網路（Host Network）讓容器直接使用 Raspberry Pi 的網路，因此不必修改 Ollama 設定。

1. 執行以下指令。

```bash
docker run -d \
  --name open-webui \
  --network host \
  -v open-webui:/app/backend/data \
  -e OLLAMA_BASE_URL=http://127.0.0.1:11434 \
  --restart always \
  ghcr.io/open-webui/open-webui:main
```

2. 查看容器狀態。

```bash
docker ps --filter name=open-webui
```

**預期結果**：`STATUS` 起初顯示 `health: starting`，準備完成後變成 `healthy`。

<details>
<summary>想在 Raspberry Pi 使用橋接網路</summary>

日後要加入 MCP 等其他容器時，橋接網路（Bridge Network）較容易管理。Ollama 預設只接受本機連線，所以容器會連不上。

1. 先[讓 Ollama 接受其他連線](../ollama安裝流程說明/開放其他裝置連線.md)。
2. 依照 [Docker Compose 選項 2](../Docker_compose快速部署open-webui/實作專案內容/選項2/README.md) 部署。設定檔已包含所需的 `host.docker.internal`。

</details>

## 方式二：Windows 與 Mac

Docker Desktop 已內建 `host.docker.internal`，代表執行 Docker 的這台電腦。

**Mac** 在終端機執行：

```bash
docker run -d \
  --name open-webui \
  -p 8080:8080 \
  -v open-webui:/app/backend/data \
  -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
  --restart always \
  ghcr.io/open-webui/open-webui:main
```

**Windows** 在 PowerShell 執行，整段是一行：

```powershell
docker run -d --name open-webui -p 8080:8080 -v open-webui:/app/backend/data -e OLLAMA_BASE_URL=http://host.docker.internal:11434 --restart always ghcr.io/open-webui/open-webui:main
```

### 讀懂指令

| 參數 | 作用 |
| --- | --- |
| `-d` | 在背景執行 |
| `--network host` | 直接使用主機的網路，只用在方式一 |
| `-p 8080:8080` | 把電腦的埠號（Port）8080 轉送到容器，只用在方式二 |
| `-v open-webui:/app/backend/data` | 把資料存放在 Volume |
| `-e OLLAMA_BASE_URL=...` | 告訴 Open WebUI 去哪裡找 Ollama |
| `--restart always` | Docker 啟動後自動執行容器 |

## 建立管理員帳號

1. 開啟瀏覽器。在本機操作時輸入 `http://localhost:8080`；從其他裝置連到 Raspberry Pi 時，輸入 `http://<樹莓派IP>:8080`。
2. 輸入名稱、電子郵件與密碼，建立第一個帳號。
3. 在聊天畫面上方選擇模型。
4. 輸入「請用一句話介紹台北」。

**預期結果**：模型選單列出 Ollama 的模型，並能看到回答。

> 第一個註冊的帳號會成為管理員。請先完成註冊，再讓其他人連線或開放公開網址。

模型選單沒有內容時，請到[模型連線與操作](./模型操作/README.md#確認-ollama-連線)檢查網址。要使用 Gemini 等雲端模型，也在該頁設定。

## 更新與日常管理

| 想做的事 | 指令 |
| --- | --- |
| 停止 | `docker stop open-webui` |
| 啟動 | `docker start open-webui` |
| 查看紀錄 | `docker logs --tail 50 open-webui` |

### 更新版本

容器建立後不會自動更換版本。更新時要下載新版 **映像檔（Image）**，再重新建立容器。

1. [備份 `open-webui` Volume](../Docker_compose快速部署open-webui/README.md#備份資料)。使用 `docker run` 安裝時，把其中的 `docker compose stop open-webui` 換成 `docker stop open-webui`。
2. 下載新版映像檔。

```bash
docker pull ghcr.io/open-webui/open-webui:main
```

3. 移除舊容器。這個指令不會刪除 Volume。

```bash
docker rm -f open-webui
```

4. 重新執行安裝時使用的 `docker run` 指令。

**預期結果**：登入後仍能看到原本的對話。

> 不要執行 `docker volume rm open-webui`，這會刪除所有帳號與對話。

[↑ 回到本章導覽](#01-安裝-open-webui)

## 常見問題

| 狀況 | 處理方式 |
| --- | --- |
| 顯示 `container name "/open-webui" is already in use` | 已有同名容器。執行 `docker start open-webui`，或依更新步驟重新建立 |
| 顯示 `port is already allocated` | 埠號 8080 已被使用。方式二可改成 `-p 3000:8080`，再開啟 `http://localhost:3000` |
| 瀏覽器無法開啟 | 等狀態變成 `healthy`，再用 `docker logs --tail 50 open-webui` 查看錯誤 |
| 可以登入，但沒有模型 | 確認 `ollama list` 有模型，並檢查[連線網址](./模型操作/README.md#確認-ollama-連線) |
| 想加入 `GEMINI_API_KEY` | 這個變數只用於產生圖片。請改在[連線設定](./模型操作/README.md#加入雲端模型)加入 Gemini |

## 自我檢核

- [ ] `docker ps` 顯示 `open-webui` 為 `healthy`。
- [ ] 已建立管理員帳號，並得到模型回答。
- [ ] 知道資料存放在哪個 Volume，以及更新時要保留什麼。

---

[🏠 回總覽](./README.md) ｜ [02 基本設定 ➔](./OpenWebUI操作說明.md)
