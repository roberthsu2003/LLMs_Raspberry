[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [動作按鈕](../05_動作按鈕Action.md) › 匯出 Excel

# 匯出 Excel

客服主管想檢查一整段對話，依序查看每則提問與回答。這個 **動作按鈕（Action）** 會把對話整理成表格，下載為 `.xlsx`。

下載檔案的原理請先看[匯出 Word](./導出為Word檔.md)。

## 步驟

1. 新增函式，名稱填入 `匯出 Excel`。
2. 貼上下方程式碼並儲存。
3. 啟用函式，並[指派給一個測試模型](../02_安裝啟用與指派.md#依類型指派)。
4. 完成至少兩次問答後，點選最後一則訊息下方的按鈕。

```python
"""
title: 匯出 Excel
author: 教學用
version: 2.0
description: 將整段對話下載成 Excel 檔案
requirements: pandas, openpyxl
"""

import base64
import json
from datetime import datetime
from io import BytesIO

import pandas as pd

MIME_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"


def build_download_js(data: bytes, filename: str, mime_type: str) -> str:
    """產生讓瀏覽器下載檔案的 JavaScript"""
    encoded = base64.b64encode(data).decode("ascii")
    return f"""
        const bytes = Uint8Array.from(atob({json.dumps(encoded)}), c => c.charCodeAt(0));
        const url = URL.createObjectURL(new Blob([bytes], {{ type: {json.dumps(mime_type)} }}));
        const link = document.createElement("a");
        link.href = url;
        link.download = {json.dumps(filename)};
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 10000);
        return true;
    """


class Action:
    async def action(self, body: dict, __event_call__=None) -> None:
        messages = body.get("messages", [])
        if not messages or not __event_call__:
            return

        # 1. 每則訊息整理成一列
        names = {"user": "使用者", "assistant": "AI"}
        rows = [
            {
                "順序": index,
                "發言者": names.get(message.get("role"), message.get("role")),
                "內容": message.get("content", ""),
            }
            for index, message in enumerate(messages, start=1)
        ]

        # 2. 製作 Excel，存進記憶體
        buffer = BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            table = pd.DataFrame(rows)
            table.to_excel(writer, sheet_name="對話紀錄", index=False)
            # 以等號開頭的訊息要存成文字，避免被當成公式
            for row in writer.sheets["對話紀錄"].iter_rows(min_row=2):
                for cell in row:
                    if cell.data_type == "f":
                        cell.data_type = "s"

        # 3. 請瀏覽器下載
        filename = f"對話紀錄_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
        await __event_call__(
            {
                "type": "execute",
                "data": {"code": build_download_js(buffer.getvalue(), filename, MIME_TYPE)},
            }
        )
```

**預期結果**：下載的檔案有「順序」「發言者」「內容」三欄，列數與對話的訊息數相同。

## 讀懂程式

- `rows` 的每個項目對應試算表的一列，項目中的名稱就是欄位標題。
- `pd.DataFrame(rows)` 把清單轉成表格。
- `sheet_name` 是工作表名稱，可以自行修改。

## 自己改改看

在 `rows` 加入 `"字數": len(message.get("content", ""))`，重新匯出後確認多了一欄。

[⬅️ 匯出 Word](./導出為Word檔.md) ｜ [🏠 回總覽](../README.md) ｜ [選擇匯出格式 ➔](./多重格式導出.md)
