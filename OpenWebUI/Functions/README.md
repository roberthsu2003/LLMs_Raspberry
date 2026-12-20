[課程總覽](../../README.md) › Functions 總覽

# Open WebUI 函式（Functions）

**函式（Function）** 是在 Open WebUI 內執行的 Python 擴充程式。你可以用它修改每次對話的內容、在訊息下方加按鈕，或在模型選單新增一個自訂模型。

![過濾器、自訂模型與動作按鈕在一次對話中的位置](./images/function-types.svg)

## 適合哪些情境

- 希望每次回答的結尾，都自動加上公司聲明。
- 想把回答匯出成 Word、Excel，或傳到自己的手機。
- 想用對話方式查詢 YouBike，或填寫公司的 Word 表單。

## 開始前準備

- 可以登入的 Open WebUI，帳號具備 **管理員** 權限。尚未安裝請先看[安裝流程](../OpenWebUI簡易安裝流程說明.md)。
- 能看懂 Python 的變數、函式與 `class`。範例可以直接貼上執行，不必從頭撰寫。
- 使用 Ollama 的範例，需先用 `ollama list` 確認模型名稱。

> 函式的程式碼在伺服器上執行，可以讀寫檔案與連線網路。只安裝你信任且看過內容的程式。

## 快速開始

從 [02 安裝、啟用與指派](./02_安裝啟用與指派.md) 貼上第一個函式，在聊天畫面看到結果後，再依序閱讀其他章節。

## 章節導覽

| 章節 | 你會完成什麼 |
| --- | --- |
| [01 認識函式](./01_認識函式.md) | 分辨三種函式，並知道何時該改用工具 |
| [02 安裝、啟用與指派](./02_安裝啟用與指派.md) | 讓第一個函式出現在聊天畫面 |
| [03 設定項目 Valves](./03_設定項目Valves.md) | 不改程式碼就能調整參數 |
| [04 過濾器 Filter](./04_過濾器Filter.md) | 自動修改提問或回答 |
| [05 動作按鈕 Action](./05_動作按鈕Action.md) | 在訊息下方新增按鈕 |
| [06 自訂模型 Pipe](./06_自訂模型Pipe.md) | 在模型選單新增自己的模型 |

## 實作範例

### 過濾器（Filter）

| 範例 | 成果 |
| --- | --- |
| [最簡單的結構](./filter/最簡單Filter結構.md) | 認識 `inlet` 與 `outlet` |
| [在回答結尾加上聲明](./filter/在AI回答結尾自動加文字.md) | 每則回答都附上固定文字 |
| [在回答結尾加上「天天開心」](./filter/在回答結尾加天天開心.md) | 只修改最後一則 AI 回答 |
| [提問翻成英文並附上公司資料](./filter/繁中轉換為英文.md) | 送進模型前先翻譯 |
| [測試與除錯](./filter/Filter的測試和Debug.md) | 在自己的電腦測試過濾器 |

### 動作按鈕（Action）

| 範例 | 成果 |
| --- | --- |
| [事件發射器](./action/事件發射器.md) | 執行時顯示進度 |
| [生成 QR Code](./action/生成QRCode.md) | 把訊息變成 QR Code |
| [匯出 Word](./action/導出為Word檔.md) | 下載最後一則回答 |
| [匯出 Excel](./action/導出為Excel檔.md) | 下載整段對話 |
| [選擇匯出格式](./action/多重格式導出.md) | 從三種格式選一種下載 |
| [保存對話到伺服器](./action/保存會話到檔案.md) | 在 Raspberry Pi 留下備份 |
| [中英翻譯小助手](./action/中英翻譯小助手.md) | 跳出輸入框並翻譯 |
| [送出 Telegram 通知](./action/送出Telegram通知.md) | 把回答傳到手機 |

### 自訂模型（Pipe）

| 範例 | 成果 |
| --- | --- |
| [串接 Ollama](./Pipe/串接本機ollama_api.md) | 透過程式呼叫 Ollama |
| [串接 Gemini](./Pipe/串接外部api_proxy_pipe.md) | 使用 Google 的雲端模型 |
| [台北市 YouBike 查詢](./Pipe/台北市youbike即時查詢.md) | 用對話查詢即時車輛數 |
| [履歷表單助手](./Pipe/docx檔含佔位符_template/README.md) | 把對話內容填入 Word 範本 |

## 參考資料

- [Open WebUI 官方文件：Functions](https://docs.openwebui.com/features/extensibility/plugin/functions/)

[🏠 回課程總覽](../../README.md) ｜ [開始 01 認識函式 ➔](./01_認識函式.md)
