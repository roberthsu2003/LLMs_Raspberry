# run_pipe.py - 不啟動 Open WebUI，直接執行 Pipe
import asyncio
import sys

from wikipedia_pipe_zh import Pipe


async def show_event(event: dict):
    """代替 Open WebUI 顯示處理狀態"""
    print("[狀態]", event["data"]["description"])


async def main():
    question = sys.argv[1] if len(sys.argv) > 1 else "樹莓派"
    body = {"messages": [{"role": "user", "content": question}]}
    print(await Pipe().pipe(body, __event_emitter__=show_event))


asyncio.run(main())
