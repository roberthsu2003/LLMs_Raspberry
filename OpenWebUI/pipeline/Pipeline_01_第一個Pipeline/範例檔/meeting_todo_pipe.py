"""
title: 會議待辦整理
author: 教學用
version: 1.0
requirements: httpx, pydantic
"""

import json

import httpx
from pydantic import BaseModel, Field

PROMPT = """請從會議紀錄找出待辦事項，只輸出 JSON，不要加上其他說明。
格式：{"todos": [{"task": "工作內容", "owner": "負責人", "due": "期限"}]}
會議紀錄沒有提到的負責人或期限，請填入空字串，不可自行推測。"""


class Pipe:
    class Valves(BaseModel):
        OLLAMA_URL: str = Field(
            default="http://127.0.0.1:11434",
            description="Ollama 網址，橋接網路請改用 http://host.docker.internal:11434",
        )
        OLLAMA_MODEL: str = Field(
            default="gemma3:4b",
            description="模型名稱，需與 ollama list 顯示的相同",
        )
        TIMEOUT: int = Field(default=300, ge=1, description="最長等待秒數")

    def __init__(self):
        self.valves = self.Valves()

    async def _extract(self, notes: str) -> str:
        """步驟二：請模型找出待辦事項"""
        async with httpx.AsyncClient(timeout=self.valves.TIMEOUT) as client:
            response = await client.post(
                f"{self.valves.OLLAMA_URL}/api/chat",
                json={
                    "model": self.valves.OLLAMA_MODEL,
                    "messages": [
                        {"role": "system", "content": PROMPT},
                        {"role": "user", "content": notes},
                    ],
                    "format": "json",
                    "stream": False,
                    "options": {"temperature": 0},
                },
            )
            response.raise_for_status()
            return response.json()["message"]["content"]

    def _to_table(self, answer: str) -> str:
        """步驟三：檢查資料並製作表格"""
        data = json.loads(answer)
        todos = data.get("todos", []) if isinstance(data, dict) else []

        def cell(value) -> str:
            text = str(value or "").replace("|", "／").replace("\n", " ").strip()
            return text or "⚠️ 待確認"

        rows = [
            f"| {cell(todo.get('task'))} | {cell(todo.get('owner'))} | {cell(todo.get('due'))} |"
            for todo in todos
            if isinstance(todo, dict)
        ]
        if not rows:
            return "這份會議紀錄沒有找到待辦事項。"

        table = "\n".join(["| 待辦事項 | 負責人 | 期限 |", "| --- | --- | --- |", *rows])
        return f"{table}\n\n共 {len(rows)} 項。請對照原始紀錄後再寄出。"

    async def pipe(
        self,
        body: dict,
        __task__: str | None = None,
        __event_emitter__=None,
    ) -> str:
        # 系統要求產生標題、標籤或跟進問題時，直接回覆固定內容
        if __task__:
            replies = {
                "title_generation": {"title": "會議待辦整理"},
                "tags_generation": {"tags": ["會議"]},
                "follow_up_generation": {"follow_ups": []},
            }
            return json.dumps(replies.get(__task__, {}), ensure_ascii=False)

        async def show_status(text: str, done: bool = False):
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "status", "data": {"description": text, "done": done}}
                )

        # 步驟一：檢查輸入內容
        notes = body["messages"][-1]["content"]
        if not isinstance(notes, str) or len(notes.strip()) < 20:
            return "請貼上會議紀錄的文字，至少 20 個字。"

        await show_status("正在找出待辦事項...")
        try:
            answer = await self._extract(notes)
            table = self._to_table(answer)
        except httpx.HTTPStatusError as error:
            await show_status("模型無法使用", done=True)
            return f"Ollama 回應 {error.response.status_code}，請確認模型名稱是否正確。"
        except httpx.HTTPError as error:
            await show_status("連線失敗", done=True)
            return f"無法連線到 Ollama（{type(error).__name__}），請檢查網址設定。"
        except (ValueError, KeyError):
            await show_status("格式不正確", done=True)
            return "模型傳回的格式不正確，請再試一次或換用其他模型。"

        await show_status("整理完成", done=True)
        return table
