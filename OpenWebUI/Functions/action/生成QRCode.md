[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [動作按鈕](../05_動作按鈕Action.md) › 生成 QR Code

# 生成 QR Code

行政人員想把活動網址印在海報上。請 AI 整理出網址後，點一下 **動作按鈕（Action）** 就能產生 QR Code。

## 步驟

1. 新增函式，名稱填入 `生成 QR Code`。
2. 貼上下方程式碼並儲存。
3. 啟用函式，並[指派給一個測試模型](../02_安裝啟用與指派.md#依類型指派)。
4. 輸入 `請只回覆這個網址，不要加其他文字：https://www.raspberrypi.com`。
5. 點選回答下方的按鈕。
6. 用手機掃描畫面上的圖片。

```python
"""
title: 生成 QR Code
author: 教學用
version: 0.1.0
requirements: qrcode[pil], pydantic
"""

from pydantic import BaseModel
import qrcode
import base64
from io import BytesIO
from typing import Optional
from PIL import Image

class Action:
    class Valves(BaseModel):
        size: int = 10

    def __init__(self):
        self.valves = self.Valves()

    async def action(
        self,
        body: dict,
        __user__=None,
        __event_emitter__=None,
        __event_call__=None,
    ) -> Optional[dict]:
        """將訊息文字編碼為 QR Code 圖片"""

        messages = body.get("messages", [])
        if not messages:
            return {"status": "empty"}

        last_message = messages[-1]
        message_content = last_message.get("content", "")[:500]  # QR 有大小限制

        if not message_content:
            return {"status": "empty"}

        try:
            # 生成 QR Code
            qr = qrcode.QRCode(box_size=self.valves.size)
            qr.add_data(message_content)
            qr.make()

            # 轉成可以調整大小的圖片
            img = qr.make_image().convert("RGB")

            # 圖片寬度超過 250 像素時縮小
            max_size = 250
            if img.size[0] > max_size:
                ratio = max_size / float(img.size[0])
                new_size = (max_size, int(float(img.size[1]) * ratio))
                # NEAREST 能保持黑白邊緣清楚
                img = img.resize(new_size, Image.NEAREST)

            # 轉成 Base64
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            img_base64 = base64.b64encode(buffer.getvalue()).decode()

            if __event_emitter__:
                await __event_emitter__(
                    {
                        "type": "message",
                        # 使用 Markdown 圖片語法顯示
                        "data": {"content": f"\n\n✅ QR Code 已生成！\n\n![QR Code](data:image/png;base64,{img_base64})"},
                    }
                )

        except Exception as e:
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "message", "data": {"content": f"\n\n❌ 生成失敗: {str(e)}"}}
                )

        return {"status": "completed"}
```

**預期結果**：訊息下方出現 QR Code，手機掃描後顯示回答中的網址。

## 執行流程

![取出訊息、產生圖片並顯示在對話中的流程](../images/qrcode.svg)

## 讀懂程式

- `messages[-1]` 取出被點選的訊息。`[:500]` 只保留前 500 個字元，因為內容越長，圖案越密，也越難掃描。
- `resize(...)` 把過寬的圖片縮到 250 像素。`Image.NEAREST` 能保持黑白邊緣清楚。
- `base64.b64encode(...)` 把圖片轉成文字，才能直接放進訊息。

> 圖片資料會留在對話中，後續提問也可能一併送給模型。產生圖片後，建議開啟新對話再處理其他工作。

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 掃描後出現一整段文字 | 回答含有其他說明，請要求 AI 只回覆網址 |
| 手機掃不到 | 內容太長或圖片太小，請縮短內容 |

[⬅️ 事件發射器](./事件發射器.md) ｜ [🏠 回總覽](../README.md) ｜ [匯出 Word ➔](./導出為Word檔.md)
