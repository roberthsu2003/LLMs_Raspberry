[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [動作按鈕](../05_動作按鈕Action.md) › 送出 Telegram 通知

# 送出 Telegram 通知

會議前請 AI 整理好重點，接著想傳到手機隨時查看。這個 **動作按鈕（Action）** 會把選取的訊息傳到你的 Telegram。

**本章導覽** ｜ [建立機器人](#建立機器人) ｜ [安裝按鈕](#安裝按鈕) ｜ [執行流程](#執行流程) ｜ [讀懂程式](#讀懂程式) ｜ [常見問題](#常見問題)

## 建立機器人

1. 在 Telegram 搜尋 `@BotFather`，確認有官方驗證標記後開啟對話。
2. 輸入 `/newbot`，依指示設定名稱。
3. 記下取得的 `HTTP API Token`。
4. 搜尋 `@userinfobot` 並按下 `Start`。
5. 記下 `Id` 後方的數字，這就是你的 `Chat ID`。
6. 搜尋剛才建立的機器人，開啟對話並按下 `Start`。

> 第 6 步不可省略。Telegram 不允許機器人主動傳訊息給尚未開啟對話的人。

> `HTTP API Token` 等同機器人的密碼，請勿截圖分享。`@userinfobot` 由第三方提供，只需按下 `Start`，不要傳送其他資料。

## 安裝按鈕

1. 在 Open WebUI 新增函式，名稱填入 `送出 Telegram 通知`。
2. 貼上下方程式碼並儲存。
3. 點選齒輪圖示，填入 `bot_token` 與 `chat_id`。
4. 啟用函式，並[指派給一個測試模型](../02_安裝啟用與指派.md#依類型指派)。
5. 取得任一回答後，點選訊息下方的按鈕。

```python
"""
title: 送出 Telegram 通知
author: 教學用
version: 0.1.0
requirements: requests, pydantic
"""

from pydantic import BaseModel, Field
from typing import Optional
import asyncio
import requests

class Action:
    class Valves(BaseModel):
        bot_token: str = Field(
            default="",
            description="Telegram Bot Token (從 @BotFather 取得)"
        )
        chat_id: str = Field(
            default="",
            description="你的 Telegram Chat ID (可向 @userinfobot 查詢)"
        )

    def __init__(self):
        self.valves = self.Valves()

    async def action(
        self,
        body: dict,
        __user__=None,
        __event_emitter__=None,
        __event_call__=None,
    ) -> Optional[dict]:
        """將訊息發送到 Telegram"""

        # 安全取得最後一句對話
        messages = body.get("messages", [])
        if not messages:
            return {"status": "empty"}

        last_message = messages[-1]
        message_content = last_message.get("content", "")

        if not self.valves.bot_token or not self.valves.chat_id:
            if __event_emitter__:
                await __event_emitter__({
                    "type": "message",
                    "data": {
                        "content": "\n\n❌ 未設定 Telegram 機器人 Token 或 Chat ID"
                    }
                })
            return {"status": "failed"}

        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {
                    "description": "正在發送到 Telegram...",
                    "done": False
                }
            })

        try:
            # Telegram Bot API URL
            api_url = f"https://api.telegram.org/bot{self.valves.bot_token}/sendMessage"

            # 確保訊息不會超過 Telegram 的 4096 字元上限
            if len(message_content) > 4000:
                message_content = message_content[:4000] + "...\n\n（內容過長，已截短）"

            # 加入發送者名稱提示
            sender = __user__.get("name", "一般使用者") if __user__ else "使用者"
            formatted_msg = f"🔔 來自 {sender} 的通知：\n\n{message_content}"

            payload = {
                "chat_id": self.valves.chat_id,
                "text": formatted_msg
                # 不設定 parse_mode，避免未成對的星號或底線造成傳送失敗
            }

            response = await asyncio.to_thread(
                requests.post, api_url, json=payload, timeout=10
            )
            result = response.json()

            if __event_emitter__:
                if response.status_code == 200 and result.get("ok"):
                    await __event_emitter__({
                        "type": "message",
                        "data": {
                            "content": "\n\n✅ 訊息已傳送到 Telegram。"
                        }
                    })
                else:
                    await __event_emitter__({
                        "type": "message",
                        "data": {
                            "content": f"\n\n❌ Telegram 發送失敗: {result.get('description', '未知錯誤')}"
                        }
                    })
        except Exception as e:
            # 錯誤內容可能含有 Token，因此只顯示錯誤類型
            if __event_emitter__:
                await __event_emitter__({
                    "type": "message",
                    "data": {
                        "content": f"\n\n❌ 無法連線到 Telegram：{type(e).__name__}"
                    }
                })

        if __event_emitter__:
            await __event_emitter__({
                "type": "status",
                "data": {"description": "處理完成", "done": True}
            })
        return {"status": "completed"}
```

**預期結果**：手機收到 Telegram 訊息，聊天畫面也顯示傳送成功。

> 所有能使用這個按鈕的人，都會把訊息傳到同一個 `chat_id`。訊息會經過 Telegram 的伺服器，請勿傳送機密資料。

## 執行流程

![檢查設定、傳送訊息並顯示結果的流程](../images/telegram.svg)

## 讀懂程式

- **截短過長的訊息**：Telegram 每則訊息上限是 4096 個字元，程式只保留前 4000 個字元。
- **使用純文字**：AI 回答中的 `*` 或 `_` 若沒有成對，Telegram 會拒絕整則訊息，因此不設定 `parse_mode`。
- **回報進度**：傳送前顯示狀態，完成後顯示成功或失敗原因。

## 常見問題

| 訊息 | 處理方式 |
| --- | --- |
| `chat not found` | 確認 `chat_id` 正確，並已在機器人的對話中按下 `Start` |
| `Unauthorized` | `bot_token` 錯誤或已失效，請向 `@BotFather` 重新取得 |
| 未設定 Token 或 Chat ID | 回到設定項目填寫兩個欄位並儲存 |

[⬅️ 中英翻譯小助手](./中英翻譯小助手.md) ｜ [🏠 回總覽](../README.md)
