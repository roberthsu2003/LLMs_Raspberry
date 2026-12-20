[課程總覽](../../README.md) › [Open WebUI 總覽](../README.md) › [08 技能](./README.md) › 範例二：精準計算機

**技能範例** ｜ [範例一：常用提示詞](./範例1_基礎Prompt_無程式碼.md) ｜ [會議記錄技能](./open-webui_skill範例.md) ｜ [辦公室技能清單](./最常用skill清單.md) ｜ [讀取上傳檔案](./如何讓skill讀取使用者上傳檔案.md) ｜ **範例二：精準計算機** ｜ [範例三：讀取 CSV](./範例3_高階Python_檔案讀取與狀態回報.md)

# 範例二：精準計算機

**本章導覽** ｜ [建立計算機](#建立計算機) ｜ [測試計算](#測試計算) ｜ [讀懂重點](#讀懂重點) ｜ [自己改改看](#自己改改看) ｜ [自我檢核](#自我檢核)

語言模型依照文字規律產生答案，計算多位數時容易出錯。這個工具改由 Python 計算，模型只負責判斷要算什麼。

請先了解[工具的基本結構](../工具.md#讀懂工具的結構)。

## 建立計算機

1. 到「**工作區 → 工具**」，新增一個工具。
2. 貼上 [calculator_tool.py](../工具範例/calculator_tool.py) 的完整內容。

```python
"""
title: 精準計算機
description: 由 Python 執行四則運算，避免模型自行推算數字
version: 2.0.0
"""

from decimal import Decimal
from typing import Literal


class Tools:
    async def calculate(
        self,
        number1: float,
        number2: float,
        operation: Literal["add", "subtract", "multiply", "divide"],
    ) -> str:
        """
        精確計算兩個數字的加、減、乘、除。需要算術結果時使用，不要自行心算。

        :param number1: 第一個數字
        :param number2: 第二個數字，相除時為除數
        :param operation: 運算方式：add 加、subtract 減、multiply 乘、divide 除
        """
        # 先轉成文字再建立 Decimal，避免 0.1 + 0.2 出現 0.30000000000000004。
        a, b = Decimal(str(number1)), Decimal(str(number2))

        if operation == "add":
            result = a + b
        elif operation == "subtract":
            result = a - b
        elif operation == "multiply":
            result = a * b
        elif operation == "divide":
            if b == 0:
                return "除數不能是 0，請提供其他數字。"
            result = a / b
        else:
            return "不支援這種運算，請使用 add、subtract、multiply 或 divide。"

        return f"計算結果：{result}"
```

3. 確認名稱與說明，再儲存。

## 測試計算

1. 開啟新對話，在「**+**」選單開啟計算機工具。
2. 輸入「請用工具計算 2345.67 乘以 9876.54」。

**預期結果**：畫面顯示呼叫 `calculate`，答案是 `23167103.5818`。展開工具紀錄，可看到傳入的兩個數字與 `multiply`。

3. 輸入「請用工具計算 10 除以 0」。

**預期結果**：回答說明除數不能是 0，而不是顯示程式錯誤。

## 讀懂重點

| 程式 | 用途 |
| --- | --- |
| `Literal["add", ...]` | 限制只能選擇四種運算，避免模型傳入「乘」或 `×` |
| `Decimal(str(number1))` | 使用十進位計算，`0.1 + 0.2` 會得到 `0.3` |
| `return "除數不能是 0..."` | 把錯誤寫成模型能轉述的說明 |

新版 Open WebUI 已內建簡單的計算功能。這個範例的目的是學會限制參數與處理錯誤，同樣的做法可以用在公司的折扣或運費公式。

## 自己改改看

加入「次方」運算，讓工具可以計算 2 的 10 次方。

<details>
<summary>查看參考答案</summary>

1. 在 `Literal` 加入 `"power"`。
2. 在 `:param operation:` 加入 `power 次方`。
3. 在 `else` 前加入以下程式碼。

```python
        elif operation == "power":
            if abs(b) > 100:
                return "次方必須介於 -100 到 100。"
            if a == 0 and b < 0:
                return "0 不能使用負數次方。"
            result = a**b
```

限制次方大小，可以避免過大的計算占用伺服器（Server）。

</details>

[↑ 回到本章導覽](#範例二精準計算機)

## 自我檢核

- [ ] 能在工具紀錄中看到傳入的參數。
- [ ] 除以 0 時能得到清楚的說明。
- [ ] 能說明 `Literal` 如何減少錯誤。

---

[⬅️ 讀取上傳檔案](./如何讓skill讀取使用者上傳檔案.md) ｜ [🏠 回技能總覽](./README.md) ｜ [範例三：讀取 CSV ➔](./範例3_高階Python_檔案讀取與狀態回報.md)
