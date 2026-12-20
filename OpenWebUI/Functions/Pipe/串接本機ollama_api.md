[課程總覽](../../../README.md) › [Functions 總覽](../README.md) › [自訂模型](../06_自訂模型Pipe.md) › 串接 Ollama

# 串接 Ollama

這個 **自訂模型（Pipe）** 會把對話轉送給 Ollama，再把回答顯示在 Open WebUI。完成後，你可以在轉送前後加入自己的處理步驟。

> 只想使用 Ollama 的模型時，在 Open WebUI 設定連線即可，不需要這支程式。

## 開始前準備

1. 在 Raspberry Pi 執行 `ollama list`，確認 Ollama 正在執行。
2. 記下要使用的模型名稱。沒有模型時，先執行 `ollama pull gemma2:2b`。

> 名稱結尾是 `-cloud` 的模型在 Ollama 的雲端執行，對話內容會離開你的主機。資料必須留在本機時，請填入已下載的模型。

## 確認連線網址

| Open WebUI 的執行方式 | `OLLAMA_API_URL` |
| --- | --- |
| 使用 `--network=host`（本教材的 Raspberry Pi 安裝方式） | `http://127.0.0.1:11434/v1/chat/completions` |
| 使用 `-p 8080:8080`，並加上 `--add-host=host.docker.internal:host-gateway` | `http://host.docker.internal:11434/v1/chat/completions` |

第二種方式中，容器內的 `127.0.0.1` 指向容器自己。Ollama 也要[開放其他裝置連線](../../../ollama安裝流程說明/開放其他裝置連線.md)，才會接受來自容器的連線。

## 步驟

1. 新增函式，名稱填入 `Ollama 轉送模型`。
2. 貼上下方程式碼並儲存。
3. 點選齒輪圖示，填入模型名稱與連線網址。
4. 啟用函式。
5. 在聊天畫面選擇這個模型，輸入 `請用一句話介紹自己`。

```python
"""
title: Ollama 轉送模型
author: 教學用
version: 2.0
requirements: requests, pydantic
"""

import asyncio

import requests
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        OLLAMA_API_URL: str = Field(
            default="http://127.0.0.1:11434/v1/chat/completions",
            description="Ollama 的對話網址",
        )
        OLLAMA_MODEL: str = Field(
            default="gemma4:31b-cloud",
            description="模型名稱，需與 ollama list 顯示的相同",
        )
        TIMEOUT: int = Field(default=300, description="最長等待秒數")

    def __init__(self):
        self.valves = self.Valves()

    def _call_ollama(self, messages: list) -> str:
        response = requests.post(
            self.valves.OLLAMA_API_URL,
            json={
                "model": self.valves.OLLAMA_MODEL,
                "messages": messages,
                "stream": False,
            },
            timeout=self.valves.TIMEOUT,
        )
        response.raise_for_status()
        return response.json()["choices"][0]["message"]["content"]

    async def pipe(self, body: dict, __event_emitter__=None) -> str:
        async def show_status(text: str, done: bool = False):
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "status", "data": {"description": text, "done": done}}
                )

        await show_status("正在等待 Ollama 回應...")
        try:
            # 放到另一個執行緒等待，避免其他人的對話一起停住
            answer = await asyncio.to_thread(self._call_ollama, body.get("messages", []))
            await show_status("回應完成", done=True)
            return answer
        except requests.exceptions.ConnectionError:
            await show_status("連線失敗", done=True)
            return f"❌ 無法連線到 {self.valves.OLLAMA_API_URL}，請確認 Ollama 正在執行且網址正確。"
        except Exception as error:
            await show_status("執行失敗", done=True)
            return f"❌ 呼叫 Ollama 失敗：{error}"
```

**預期結果**：先出現「正在等待 Ollama 回應...」，接著顯示模型的回答。

## 讀懂程式

- Ollama 提供與 OpenAI 相同格式的 **應用程式介面（API）**，因此 `messages` 可以直接轉送，不必轉換。
- `"stream": False` 表示等回答全部產生後再一次顯示。
- `response.raise_for_status()` 在伺服器回報錯誤時停止執行，並進入 `except` 區塊。
- `TIMEOUT` 設為 300 秒，是因為 Raspberry Pi 執行模型需要較久。

## 自己改改看

在 `_call_ollama` 的 `messages` 前加入系統提示詞，讓模型固定用條列方式回答。

```python
messages = [{"role": "system", "content": "請一律用三個重點條列回答。"}] + messages
```

## 常見問題

| 現象 | 處理方式 |
| --- | --- |
| 無法連線 | 依[確認連線網址](#確認連線網址)核對設定 |
| `404 Client Error` | 模型名稱錯誤或尚未下載 |
| 等待後顯示逾時 | 改用較小的模型，或提高 `TIMEOUT` |

[🏠 回總覽](../README.md) ｜ [串接 Gemini ➔](./串接外部api_proxy_pipe.md)
