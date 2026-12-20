[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [自訂模型](../06_自訂模型Pipe.md) › 串接 Gemini

# 串接 Gemini

Raspberry Pi 跑不動大型模型時，可以把較困難的問題交給雲端。這個 **自訂模型（Pipe）** 會把對話送到 Google Gemini，再把回答顯示在 Open WebUI。

## 開始前準備

1. 開啟 [Google AI Studio](https://aistudio.google.com/) 並登入。
2. 按下 `Get API key` 建立金鑰。
3. 記下金鑰，稍後填入設定項目。

> 對話內容會送到 Google。免費方案的資料可能用於改善產品，請勿輸入機密或個人資料。

## 步驟

1. 新增函式，名稱填入 `Gemini 轉送模型`。
2. 貼上下方程式碼並儲存。
3. 點選齒輪圖示，在 `GEMINI_API_KEY` 填入金鑰。
4. 啟用函式。
5. 在聊天畫面選擇這個模型，輸入 `請用一句話介紹 Raspberry Pi`。

```python
"""
title: Gemini 轉送模型
author: 教學用
version: 2.0
requirements: google-genai>=1.0.0, pydantic
"""

import os

from google import genai
from google.genai import types
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        GEMINI_API_KEY: str = Field(default="", description="Gemini 金鑰")
        GEMINI_MODEL: str = Field(default="gemini-flash-latest", description="模型名稱")

    def __init__(self):
        self.valves = self.Valves()

    def _convert(self, messages: list) -> tuple[str, list]:
        """把 Open WebUI 的訊息轉成 Gemini 的格式"""
        system_texts = []
        contents = []
        for message in messages:
            text = message.get("content", "")
            if message.get("role") == "system":
                system_texts.append(text)
                continue
            role = "user" if message.get("role") == "user" else "model"
            contents.append(types.Content(role=role, parts=[types.Part(text=text)]))
        return "\n".join(system_texts), contents

    async def pipe(self, body: dict, __event_emitter__=None) -> str:
        async def show_status(text: str, done: bool = False):
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "status", "data": {"description": text, "done": done}}
                )

        api_key = self.valves.GEMINI_API_KEY or os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            return "❌ 請在設定項目填寫 GEMINI_API_KEY。"

        await show_status("正在等待 Gemini 回應...")
        try:
            system_text, contents = self._convert(body.get("messages", []))
            client = genai.Client(api_key=api_key)
            response = await client.aio.models.generate_content(
                model=self.valves.GEMINI_MODEL,
                contents=contents,
                config=types.GenerateContentConfig(system_instruction=system_text or None),
            )
            await show_status("回應完成", done=True)
            return response.text or "Gemini 沒有回傳文字，請換個方式提問。"
        except Exception as error:
            await show_status("執行失敗", done=True)
            return f"❌ 呼叫 Gemini 失敗：{error}"
```

**預期結果**：先出現「正在等待 Gemini 回應...」，接著顯示回答。

## 讀懂程式

Open WebUI 與 Gemini 使用不同的格式，`_convert` 負責轉換。

| Open WebUI 的 `role` | Gemini 的對應位置 |
| --- | --- |
| `user` | `user` |
| `assistant` | `model` |
| `system` | 獨立放在 `system_instruction` |

- 程式先讀取設定項目中的金鑰，沒有填寫才讀取環境變數。
- `client.aio` 是非同步版本，等待回答時不會讓其他人的對話停住。
- 預設的 `gemini-flash-latest` 會指向較新的 Flash 模型，不必隨版本修改程式。

<details>
<summary>用環境變數提供金鑰</summary>

在 Docker Compose 的 Open WebUI 服務加入：

```yaml
environment:
  GEMINI_API_KEY: ${GEMINI_API_KEY}
```

再於同一個資料夾的 `.env` 填入金鑰，並重新建立容器。只在主機的終端機設定變數，容器不會自動取得。請勿把含有金鑰的 `.env` 上傳到 GitHub。

</details>

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| `400` 且提到 `API key not valid` | 重新複製金鑰，確認前後沒有空白 |
| `429` | 已達使用額度，稍後再試或查看 Google AI Studio 的用量 |
| `404` | 模型名稱錯誤，請核對 `GEMINI_MODEL` |

[⬅️ 串接 Ollama](./串接本機ollama_api.md) ｜ [🏠 回總覽](../README.md) ｜ [台北市 YouBike 查詢 ➔](./台北市youbike即時查詢.md)
