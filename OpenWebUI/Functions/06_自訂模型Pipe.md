[課程總覽](../../README.md) › [Functions 總覽](./README.md) › 06 自訂模型 Pipe

**學習進度** ｜ [01 認識函式](./01_認識函式.md) ｜ [02 安裝、啟用與指派](./02_安裝啟用與指派.md) ｜ [03 設定項目 Valves](./03_設定項目Valves.md) ｜ [04 過濾器 Filter](./04_過濾器Filter.md) ｜ [05 動作按鈕 Action](./05_動作按鈕Action.md) ｜ **06 自訂模型 Pipe**

# 06 自訂模型 Pipe

**自訂模型（Pipe）** 會出現在模型選單，但內部怎麼產生回答由你決定。它可以呼叫 Ollama、查詢公開資料，甚至完全不使用 AI。

**本章導覽** ｜ [基本結構](#基本結構) ｜ [自訂跟進問題](#自訂跟進問題) ｜ [依序練習](#依序練習) ｜ [常見問題](#常見問題)

## 基本結構

[第 02 章的回聲模型](./02_安裝啟用與指派.md#安裝第一個函式)就是最小的自訂模型。

- 類別名稱必須是 `Pipe`。
- 方法名稱必須是 `pipe`，並以 `body` 接收對話。
- `body["messages"][-1]["content"]` 是使用者最後輸入的文字。
- `return` 的文字會成為模型的回答。

啟用後，模型會自動出現在選單，不必另外建立。

## 自訂跟進問題

回答結束後，Open WebUI 可以顯示幾個 **跟進問題（Follow-up）**。系統為了取得這些問題，會在背後再呼叫一次目前的模型。

回聲模型分不出這是系統的要求，會把整段指令當成提問重複一次，跟進問題因此無法正常顯示。參數 `__task__` 能告訴程式目前是哪一種要求。

1. 開啟第 02 章建立的回聲模型。
2. 用下方程式碼取代原內容並儲存。
3. 建立新對話，選擇回聲模型並送出一則訊息。

```python
"""
title: 回聲模型
author: 教學用
version: 1.1
"""

import json


class Pipe:
    def pipe(self, body: dict, __task__: str | None = None) -> str:
        if __task__ == "follow_up_generation":
            questions = ["鸚鵡平常吃什麼？", "鸚鵡會說哪些話？", "再測試一次"]
            return json.dumps({"follow_ups": questions}, ensure_ascii=False)

        user_message = body["messages"][-1]["content"]
        return f"我收到：{user_message}"
```

**預期結果**：回答下方出現三個自訂問題，點選後可直接提問。

<details>
<summary>了解程式如何分辨系統要求</summary>

- `__task__` 在一般對話中是 `None`，要求跟進問題時是 `follow_up_generation`。
- 系統需要的格式是 `{"follow_ups": ["問題一", "問題二"]}`。只回傳清單無法辨識。
- `ensure_ascii=False` 讓中文維持可閱讀的文字。
- 產生對話標題與標籤時，系統也會呼叫模型，對應的值是 `title_generation` 與 `tags_generation`。

</details>

> 沒看到跟進問題時，請檢查介面設定是否已關閉這項功能。

## 依序練習

| 順序 | 範例 | 練習重點 |
| --- | --- | --- |
| 1 | [串接 Ollama](./Pipe/串接本機ollama_api.md) | 呼叫相同格式的服務 |
| 2 | [串接 Gemini](./Pipe/串接外部api_proxy_pipe.md) | 轉換不同的資料格式 |
| 3 | [台北市 YouBike 查詢](./Pipe/台北市youbike即時查詢.md) | 分兩階段使用模型 |
| 4 | [履歷表單助手](./Pipe/docx檔含佔位符_template/README.md) | 收集資料並產生文件 |

## 常見問題

| 現象 | 檢查方式 |
| --- | --- |
| 模型選單沒有出現 | 確認類別名稱是 `Pipe`，且函式已啟用 |
| 其他人的對話一起卡住 | 等待網路回應的程式應放進 `asyncio.to_thread`，參考[串接 Ollama](./Pipe/串接本機ollama_api.md) |

## 自我檢核

- 能說明自訂模型與過濾器的差異。
- 能把三個跟進問題改成符合自己工作的內容。

[⬅️ 05 動作按鈕 Action](./05_動作按鈕Action.md) ｜ [🏠 回總覽](./README.md)
