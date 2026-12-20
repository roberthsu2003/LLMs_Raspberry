import os

from mcp.server.fastmcp import FastMCP

# host 與 port 只有在 streamable-http 模式才會使用
mcp = FastMCP("Custom Tools", host="0.0.0.0", port=8000)


@mcp.tool()
def hello(name: str) -> str:
    """向指定對象打招呼。"""
    return f"Hello {name}, 這是自訂 MCP Server"


@mcp.tool()
def add(a: int, b: int) -> int:
    """將兩個整數相加。"""
    return a + b


if __name__ == "__main__":
    # 預設使用 stdio，交給 mcpo 轉換
    mcp.run(transport=os.environ.get("MCP_TRANSPORT", "stdio"))
