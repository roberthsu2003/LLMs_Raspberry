"""
title: 中文維基百科查詢
author: 教學用
version: 1.0
requirements: httpx, pydantic
"""

import json
import re

import httpx
from pydantic import BaseModel, Field


class Pipe:
    class Valves(BaseModel):
        API_URL: str = Field(
            default="https://zh.wikipedia.org/w/api.php",
            description="維基百科的查詢網址",
        )
        SUMMARY_LENGTH: int = Field(default=300, ge=50, description="摘要最多顯示幾個字")
        MAX_TOPICS: int = Field(default=3, ge=1, description="一次最多查詢幾個主題")
        TIMEOUT: int = Field(default=15, ge=1, description="最長等待秒數")

    def __init__(self):
        self.valves = self.Valves()

    async def _search(self, topic: str) -> list[dict]:
        """搜尋主題，依相關程度傳回條目"""
        params = {
            "action": "query",
            "format": "json",
            "formatversion": 2,
            "generator": "search",
            "gsrsearch": topic,
            "gsrlimit": 4,
            "prop": "extracts|info",
            "exintro": 1,
            "explaintext": 1,
            "exlimit": "max",
            "inprop": "url|varianttitles",
            "variant": "zh-tw",
        }
        headers = {"User-Agent": "LLMs-Raspberry-Tutorial/1.0"}
        async with httpx.AsyncClient(timeout=self.valves.TIMEOUT, headers=headers) as client:
            response = await client.get(self.valves.API_URL, params=params)
            response.raise_for_status()
            pages = response.json().get("query", {}).get("pages", [])
        return sorted(pages, key=lambda page: page.get("index", 999))

    def _format(self, topic: str, pages: list[dict]) -> str:
        """將查詢結果整理成畫面上的文字"""
        if not pages:
            return f"## {topic}\n\n找不到相關條目，請換一個關鍵字。"

        def title_of(page: dict) -> str:
            return page.get("varianttitles", {}).get("zh-tw", page["title"])

        first = pages[0]
        summary = first.get("extract", "").strip() or "這個條目沒有摘要。"
        if len(summary) > self.valves.SUMMARY_LENGTH:
            summary = summary[: self.valves.SUMMARY_LENGTH] + "……"

        text = f"## {title_of(first)}\n\n{summary}\n\n[閱讀完整條目]({first['fullurl']})"
        related = [f"[{title_of(page)}]({page['fullurl']})" for page in pages[1:]]
        if related:
            text += "\n\n相關條目：" + "、".join(related)
        return text

    async def pipe(
        self,
        body: dict,
        __task__: str | None = None,
        __event_emitter__=None,
    ) -> str:
        # 系統要求產生標題、標籤或跟進問題時，不必查詢維基百科
        if __task__:
            replies = {
                "title_generation": {"title": "維基百科查詢"},
                "tags_generation": {"tags": ["維基百科"]},
                "follow_up_generation": {"follow_ups": []},
            }
            return json.dumps(replies.get(__task__, {}), ensure_ascii=False)

        async def show_status(text: str, done: bool = False):
            if __event_emitter__:
                await __event_emitter__(
                    {"type": "status", "data": {"description": text, "done": done}}
                )

        content = body["messages"][-1]["content"]
        if not isinstance(content, str):
            return "請只輸入文字，不要附加圖片。"

        # 使用半形或全形分號，一次查詢多個主題
        topics = [topic.strip() for topic in re.split("[;；]", content) if topic.strip()]
        topics = topics[: self.valves.MAX_TOPICS]
        if not topics:
            return "請輸入要查詢的主題，例如：樹莓派；Python"

        results = []
        failed = False
        for topic in topics:
            await show_status(f"正在查詢「{topic}」...")
            try:
                results.append(self._format(topic, await self._search(topic)))
            except (httpx.HTTPError, ValueError) as error:
                failed = True
                results.append(f"## {topic}\n\n查詢失敗（{type(error).__name__}），請稍後再試。")

        await show_status("部分主題查詢失敗" if failed else "查詢完成", done=True)
        return "\n\n---\n\n".join(results)
