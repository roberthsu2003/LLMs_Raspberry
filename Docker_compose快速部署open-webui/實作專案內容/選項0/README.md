[課程總覽](../../../README.md) › [Docker Compose 部署](../../README.md) › 選項 0：加入 Gemini 雲端模型

**部署方式** ｜ **選項 0：加入 Gemini 雲端模型** ｜ [選項 1：主機網路與公開網址](../選項1/README.md) ｜ [選項 2：橋接網路與公開網址](../選項2/README.md)

# 選項 0：加入 Gemini 雲端模型

**本章導覽** ｜ [準備工作](#準備工作) ｜ [啟動服務](#啟動服務) ｜ [讀懂設定檔](#讀懂設定檔) ｜ [自己改改看](#自己改改看) ｜ [常見問題](#常見問題) ｜ [自我檢核](#自我檢核)

Raspberry Pi 執行大型模型時速度較慢。加入 Google Gemini 後，可以把一般工作交給雲端模型，含有機密的內容則交給本機的 Ollama。

![在 Open WebUI 選擇 Gemini 時，提問會傳到 Google，選擇 Ollama 時則在 Raspberry Pi 執行](../../images/gemini-ollama.svg)

> 選擇 Gemini 模型時，提問與附件會傳送到 Google。請勿輸入客戶資料、密碼或公司機密。

## 準備工作

1. 在 [Google AI Studio](https://aistudio.google.com/apikey) 建立 Gemini API 金鑰（Key）。
2. 設定 [Ollama 接受其他裝置的連線](../../../ollama安裝流程說明/開放其他裝置連線.md#raspberry-pi-與-linux)。只使用 Gemini 時可略過。
3. 依照[快速開始](../../README.md#快速開始)建立 Volume 與網路。

## 啟動服務

1. 從專案根目錄進入範例資料夾。

```bash
cd Docker_compose快速部署open-webui/實作專案內容/選項0
```

2. 複製設定範本。

```bash
cp .env.example .env
```

3. 產生登入用的金鑰，並複製顯示的文字。

```bash
openssl rand -hex 32
```

4. 執行 `nano .env`，填入 Gemini API 金鑰與上一步的文字。

```text
GEMINI_API_KEY=你的 Gemini API 金鑰
WEBUI_SECRET_KEY=上一步產生的文字
```

5. 啟動服務。

```bash
docker compose up -d
```

6. 查看狀態，等待 `open-webui` 顯示 `healthy`。

```bash
docker compose ps
```

7. 開啟 `http://<樹莓派IP>:8080` 並登入。

**預期結果**：模型選單同時出現名稱含有 `gemini` 的模型，以及 Ollama 已下載的模型。選擇 Gemini 模型並輸入 `你好`，會得到回答。

## 讀懂設定檔

```yaml
name: open-webui-gemini

services:
  open-webui:
    image: ghcr.io/open-webui/open-webui:main
    container_name: open-webui
    restart: always
    networks:
      - webui-net
    ports:
      - "8080:8080" # 區域網路可用 http://<樹莓派IP>:8080 開啟
    volumes:
      - open-webui:/app/backend/data # 帳號、對話與設定
    environment:
      OLLAMA_BASE_URL: http://host.docker.internal:11434
      # Gemini 提供 OpenAI 相容格式，因此使用 OPENAI_ 開頭的設定
      OPENAI_API_BASE_URLS: https://generativelanguage.googleapis.com/v1beta/openai
      OPENAI_API_KEYS: ${GEMINI_API_KEY:?請先在 .env 填入 Gemini API 金鑰}
      WEBUI_SECRET_KEY: ${WEBUI_SECRET_KEY:-} # 登入用的金鑰，留空時自動產生
    extra_hosts:
      - "host.docker.internal:host-gateway" # 讓容器連到 Raspberry Pi 上的 Ollama

volumes:
  open-webui:
    external: true # 使用事先建立的 Volume，避免誤刪資料

networks:
  webui-net:
    external: true # 使用事先建立的網路
```

| 設定 | 用途 |
| --- | --- |
| `OPENAI_API_BASE_URLS` | Gemini 的 OpenAI 相容網址。`OPENAI` 指的是[溝通格式](../../../OpenWebUI/pipeline/Pipeline_00_認識Pipeline/README.md#什麼是-openai-相容介面)，不會連到 OpenAI |
| `OPENAI_API_KEYS` | 從 `.env` 讀取 Gemini 金鑰 |
| `OLLAMA_BASE_URL` | 從容器（Container）連到 Raspberry Pi 上的 Ollama |
| `:?` 後方的文字 | 沒有填寫金鑰時顯示的提醒 |

> Open WebUI 也有名為 `GEMINI_API_KEY` 的設定，但只用於 **產生圖片**。只設定它，模型選單不會出現 Gemini。

## 自己改改看

需要同時使用另一個 OpenAI 相容服務時，用半形分號隔開網址與金鑰，並保持相同順序。

```yaml
OPENAI_API_BASE_URLS: https://generativelanguage.googleapis.com/v1beta/openai;https://api.openai.com/v1
OPENAI_API_KEYS: ${GEMINI_API_KEY};${OPENAI_API_KEY}
```

在 `.env` 加入 `OPENAI_API_KEY`，再執行 `docker compose up -d`。

**預期結果**：模型選單出現兩個服務的模型。

[↑ 回到本章導覽](#選項-0加入-gemini-雲端模型)

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 選單沒有 Gemini | 以前在網頁儲存過連線時，檔案中的設定不會套用。到 **管理員控制台 → 設定 → 連線**，在「與 OpenAI 相容」手動新增上方網址與金鑰 |
| 出現 `Please pass a valid API key` | 重新複製金鑰，確認前後沒有空白 |
| 出現 `429` | 已達使用上限，稍後再試或查看 Google AI Studio 的用量 |
| 選單沒有 Ollama 模型 | 確認 `OLLAMA_HOST` 已設為 `0.0.0.0:11434`，並重新啟動 Ollama |

## 自我檢核

- 能分別使用 Gemini 與 Ollama 回答相同問題。
- 能說出哪一個模型會把資料傳到雲端。
- `git status` 沒有顯示 `.env`。

[🏠 回總覽](../../README.md) ｜ [選項 1：主機網路與公開網址 ➔](../選項1/README.md)
