[🏠 課程總覽](../README.md) › Ollama 總覽

# 使用 Ollama 在自己的裝置執行 AI 模型

整理內部會議紀錄時，資料不一定適合傳到雲端。**Ollama** 可以把語言模型（Large Language Model，LLM）下載到 Raspberry Pi 或電腦，讓提問與回答都留在自己的裝置。

![終端機、Open WebUI 或自己的程式把提問交給 Ollama，再由下載的模型產生回答](./images/ollama-overview.svg)

Ollama 負責下載、啟動與管理模型。之後安裝的 Open WebUI 則提供聊天畫面，兩者會一起使用。

## 先備知識與環境需求

- 使用 Raspberry Pi 5 與 **64 位元** 的 Raspberry Pi OS，建議 8 GB 以上記憶體（RAM）。
- 至少保留 10 GB 儲存空間。
- 能[使用 SSH 登入](../pi安裝流程說明/README.md)並輸入指令。

也能安裝在 macOS、Windows 或其他 Linux 電腦，請看[第 01 章](./安裝Ollama.md)。

## 快速開始

在 Raspberry Pi 執行下列步驟。

1. 安裝需要的工具。

```bash
sudo apt update && sudo apt install -y curl zstd
```

2. 安裝 Ollama。

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

3. 下載並執行小型模型。

```bash
ollama run gemma3:1b
```

4. 出現 `>>>` 後，輸入 `用一句話介紹台灣`。
5. 輸入 `/bye` 離開。

**預期結果**：模型逐字顯示回答。`gemma3:1b` 的檔案約 0.8 GB，適合確認安裝結果，正式使用請選擇較大的模型。

## 章節導覽

| 章節 | 完成後會看到 |
| --- | --- |
| [01 安裝 Ollama](./安裝Ollama.md) | 在終端機與第一個模型對話 |
| [02 選擇與管理模型](./選擇與管理模型.md) | 用相同問題比較兩個模型 |
| [03 開放其他裝置連線](./開放其他裝置連線.md) | Open WebUI 或另一台電腦能取得模型清單 |
| [04 建立自訂模型](./建立自訂模型.md) | 模型依照固定語氣與格式回覆客戶 |

完成後，可以[安裝 Open WebUI](../Docker_compose快速部署open-webui/README.md)，改用瀏覽器與模型對話。

[🏠 回課程總覽](../README.md)
