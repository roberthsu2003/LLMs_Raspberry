# test_client.py - 透過 MCP 協定測試 server.py
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("工具列表:", [tool.name for tool in tools.tools])

            # 測試其他工具時，修改工具名稱與參數
            result = await session.call_tool("add", arguments={"a": 3, "b": 5})
            print("add(3, 5) 結果:", result.content[0].text)


asyncio.run(main())
