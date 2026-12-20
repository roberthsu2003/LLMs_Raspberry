[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [過濾器](../04_過濾器Filter.md) › 最簡單的結構

# 最簡單的過濾器結構

這個 **過濾器（Filter）** 不修改任何內容，用來認識資料如何進出。之後的範例都從這個骨架延伸。

## 程式碼

```python
"""
title: 最簡單的過濾器
author: 教學用
version: 1.0
description: 示範過濾器的基本結構
"""


class Filter:
    def inlet(self, body: dict) -> dict:
        """提問送進模型之前執行"""
        return body

    def outlet(self, body: dict) -> dict:
        """模型回答完成之後執行"""
        return body
```

## 讀懂程式

**為什麼類別一定要叫 `Filter`？** Open WebUI 依類別名稱判斷函式的類型，改名後就無法辨識。

**`body` 是什麼？** 它是這次對話的資料，參數名稱不可更改。對話紀錄放在 `messages`，內容類似下面這樣。

```python
{
    "model": "模型名稱",
    "messages": [
        {"role": "user", "content": "你好"},
        {"role": "assistant", "content": "你好，需要什麼協助？"},
    ],
}
```

- `role` 是發言者。`user` 代表使用者，`assistant` 代表 AI。
- `content` 是訊息內容。
- `messages[-1]` 是最後一則訊息。

**`return body` 可以省略嗎？** 不行。少了這一行，後續流程就收不到對話資料。

## 核對結果

依[安裝步驟](../02_安裝啟用與指派.md)啟用並指派後送出訊息，對話應與平常完全相同。能正常對話，就代表結構正確。

[🏠 回總覽](../README.md) ｜ [在回答結尾加上聲明 ➔](./在AI回答結尾自動加文字.md)
