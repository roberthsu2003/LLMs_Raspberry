[課程總覽](../../README.md) › [Functions 總覽](./README.md) › 03 設定項目 Valves

**學習進度** ｜ [01 認識函式](./01_認識函式.md) ｜ [02 安裝、啟用與指派](./02_安裝啟用與指派.md) ｜ **03 設定項目 Valves** ｜ [04 過濾器 Filter](./04_過濾器Filter.md) ｜ [05 動作按鈕 Action](./05_動作按鈕Action.md) ｜ [06 自訂模型 Pipe](./06_自訂模型Pipe.md)

# 03 設定項目 Valves

公司把「免責聲明」改了三次，若文字寫在程式裡，每次都得請人修改程式。**設定項目（Valves）** 會把程式中的參數變成網頁上的欄位，管理員填完儲存即可。

## 欄位如何產生

在函式類別內定義 `Valves`，Open WebUI 就會依資料型別產生欄位。三種函式都適用。

| Python 型別 | 網頁欄位 | 適合存放 |
| --- | --- | --- |
| `str` | 文字輸入框 | 金鑰、網址、提示文字 |
| `bool` | 開關 | 是否啟用某項功能 |
| `int`、`float` | 數字輸入框 | 筆數上限、等待秒數 |

## 步驟

1. 新增一個函式，名稱填入 `提問加標記`。
2. 貼上下方程式碼並儲存。
3. 啟用函式，並[指派給一個測試模型](./02_安裝啟用與指派.md#依類型指派)。

```python
"""
title: 提問加標記
author: 教學用
version: 1.0
requirements: pydantic
"""

from pydantic import BaseModel, Field


class Filter:
    class Valves(BaseModel):
        is_active: bool = Field(default=True, description="是否加上標記")
        prefix: str = Field(default="請用三句話回答：", description="加在提問前的文字")

    def __init__(self):
        self.valves = self.Valves()

    def inlet(self, body: dict, __user__: dict | None = None) -> dict:
        if not self.valves.is_active:
            return body

        messages = body.get("messages", [])
        if messages and isinstance(messages[-1].get("content"), str):
            messages[-1]["content"] = f"{self.valves.prefix}{messages[-1]['content']}"
        return body
```

4. 在聊天畫面詢問 `什麼是 Raspberry Pi？`，觀察回答長度。
5. 回到函式清單，點選該函式的齒輪圖示。
6. 將 `prefix` 改成 `請用一句話回答：` 並儲存。
7. 建立新對話，再問一次相同問題。

**預期結果**：第二次的回答更短，而你沒有修改任何程式碼。

## 讀懂程式

- `Field(default=..., description=...)` 設定預設值與欄位說明。
- `self.valves.prefix` 讀取管理員在網頁上儲存的值。沒有修改過就使用預設值。
- `__user__` 的前後各有兩個底線。Open WebUI 依參數名稱傳入資料，少了底線就收不到使用者資訊，程式還會出錯。
- `isinstance(..., str)` 用來確認內容是文字。訊息含有圖片時，`content` 會是清單，直接相加會失敗。

> 金鑰請存在設定項目，不要寫在程式碼裡。截圖或分享設定畫面前，記得遮住金鑰。

## 自我檢核

- 關閉 `is_active` 後，提問不再加上標記。
- 能說出哪些資料適合放進設定項目。

[⬅️ 02 安裝、啟用與指派](./02_安裝啟用與指派.md) ｜ [🏠 回總覽](./README.md) ｜ [04 過濾器 Filter ➔](./04_過濾器Filter.md)
