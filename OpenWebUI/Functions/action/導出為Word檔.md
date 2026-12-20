[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [動作按鈕](../05_動作按鈕Action.md) › 匯出 Word

# 匯出 Word

業務同事請 AI 寫好客戶回覆，接著想存成 Word 交給主管修改。這個 **動作按鈕（Action）** 會把最後一則 AI 回答製作成 `.docx`，並直接下載到電腦。

## 步驟

1. 新增函式，名稱填入 `匯出 Word`。
2. 貼上下方程式碼並儲存。
3. 啟用函式，並[指派給一個測試模型](../02_安裝啟用與指派.md#依類型指派)。
4. 取得一則回答後，點選訊息下方的按鈕。

```python
"""
title: 匯出 Word
author: 教學用
version: 2.0
description: 將最後一則 AI 回答下載成 Word 檔案
requirements: python-docx
"""

import base64
import json
from datetime import datetime
from io import BytesIO

from docx import Document

MIME_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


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
    async def action(self, body: dict, __user__=None, __event_call__=None) -> None:
        # 1. 從後往前找最後一則 AI 回答
        answer = next(
            (m.get("content", "") for m in reversed(body.get("messages", []))
             if m.get("role") == "assistant"),
            "",
        )
        if not answer or not __event_call__:
            return

        # 2. 建立 Word 文件
        now = datetime.now()
        document = Document()
        document.add_heading("AI 回答紀錄", level=1)
        document.add_paragraph(f"使用者：{(__user__ or {}).get('name', '未提供')}")
        document.add_paragraph(f"匯出時間：{now:%Y-%m-%d %H:%M:%S}")
        document.add_paragraph(answer)

        # 3. 存進記憶體，不在伺服器留下檔案
        buffer = BytesIO()
        document.save(buffer)

        # 4. 請瀏覽器下載
        filename = f"AI回答_{now:%Y%m%d_%H%M%S}.docx"
        await __event_call__(
            {
                "type": "execute",
                "data": {"code": build_download_js(buffer.getvalue(), filename, MIME_TYPE)},
            }
        )
```

**預期結果**：瀏覽器下載 `AI回答_日期_時間.docx`。開啟後可看到使用者、匯出時間與回答內容。

## 執行流程

![從對話取出回答、製作 Word 並由瀏覽器下載的流程](../images/word-export.svg)

## 讀懂程式

- `Document()` 建立空白的 Word 文件，`add_paragraph()` 加入段落。想改變文件內容，修改這幾行即可。
- `BytesIO()` 是記憶體中的暫存空間，伺服器不會留下檔案。
- `build_download_js()` 可直接沿用。它把檔案轉成 **Base64 編碼**，交給瀏覽器還原並下載。
- `execute` 事件會在使用者的瀏覽器執行 JavaScript。

> 只執行自己寫的 JavaScript。不要把對話內容直接拼進 `code`，本範例以 `json.dumps()` 處理檔名與資料，避免內容被當成程式執行。

<details>
<summary>為什麼不在對話中放下載連結</summary>

舊版做法會把整個檔案寫成 `data:` 連結，放進訊息。新版 Open WebUI 基於安全考量不再開啟這類連結，點選後沒有反應。檔案內容留在對話裡，也會佔用模型能讀取的長度。

</details>

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 沒有下載 | 檢查瀏覽器是否封鎖此網站的自動下載 |
| 出現 `ModuleNotFoundError` | 確認 `requirements` 寫的是 `python-docx`，不是 `docx` |
| Word 出現 `**` 等符號 | 本範例保留原始文字，沒有轉換 Markdown 格式 |

[⬅️ 生成 QR Code](./生成QRCode.md) ｜ [🏠 回總覽](../README.md) ｜ [匯出 Excel ➔](./導出為Excel檔.md)
