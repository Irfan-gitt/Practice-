import os
import sys
from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
NPX = "npx.cmd" if sys.platform == "win32" else "npx"
load_dotenv()
TAVILY_KEY = os.getenv("TAVILY_API_KEY")
if not TAVILY_KEY:
    raise RuntimeError("TAVILY_API_KEY not found. Check your .env file.")


SERVERS = {
    "tavily": {
        "transport": "stdio",
        "command": NPX,
        "args": ["-y", "tavily-mcp@latest"],
        "env": {"TAVILY_API_KEY": TAVILY_KEY},
    },
    "fetch": {
        "transport": "stdio",
        "command": "uvx",
        "args": ["mcp-server-fetch"],
    },
    "weather": {
        "transport": "stdio",
        "command": NPX,
        "args": ["-y", "@dangahagan/weather-mcp@latest"],
    },
}


async def load_tools():
    all_tools = []
    for name, cfg in SERVERS.items():
        try:
            tools = await MultiServerMCPClient({name: cfg}).get_tools()
            print(f"✓ {name}: {[t.name for t in tools]}")
            all_tools.extend(tools)
        except BaseException as e:
            print(f"✗ {name} failed: {type(e).__name__}")
    return all_tools
