# test_wikipedia_pipe.py - 使用假資料測試，不需要網路
import asyncio
import json

import httpx
from wikipedia_pipe_zh import Pipe

PAGES = [
    {"title": "測試條目", "extract": "測" * 400, "fullurl": "https://example.com/1", "index": 1},
    {"title": "相關條目", "extract": "說明", "fullurl": "https://example.com/2", "index": 2},
]


def ask(pipe: Pipe, text: str, **kwargs) -> str:
    body = {"messages": [{"role": "user", "content": text}]}
    return asyncio.run(pipe.pipe(body, **kwargs))


def make_pipe(result) -> Pipe:
    """用假的搜尋結果取代網路查詢"""
    pipe = Pipe()

    async def fake_search(topic):
        if isinstance(result, Exception):
            raise result
        return result

    pipe._search = fake_search
    return pipe


def test_summary_is_shortened():
    answer = ask(make_pipe(PAGES), "測試")
    assert "測" * 300 + "……" in answer
    assert "測" * 301 not in answer
    assert "[相關條目](https://example.com/2)" in answer


def test_multiple_topics():
    answer = ask(make_pipe(PAGES), "主題一；主題二;主題三;主題四")
    assert answer.count("## 測試條目") == 3


def test_no_result():
    assert "找不到相關條目" in ask(make_pipe([]), "不存在的主題")


def test_connection_error():
    events = []

    async def record(event):
        events.append(event)

    answer = ask(make_pipe(httpx.ConnectError("失敗")), "測試", __event_emitter__=record)
    assert "查詢失敗" in answer
    assert events[-1]["data"]["done"] is True


def test_title_request_does_not_search():
    answer = ask(make_pipe(AssertionError("不應該查詢")), "測試", __task__="title_generation")
    assert json.loads(answer) == {"title": "維基百科查詢"}
