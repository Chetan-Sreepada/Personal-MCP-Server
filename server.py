import logging
import sys
from pathlib import Path

from dotenv import load_dotenv
from mcp.server import MCPServer

from prompts import note_prompts
from resources import notes_resources

from tools import (
    calculator_tools,
    datetime_tools,
    notes_tools,
    search_tools,
    weather_tools,
)

load_dotenv(Path(__file__).resolve().parent / ".env")

logging.basicConfig(
    level=logging.INFO,
    stream=sys.stderr,  # stdout is reserved for MCP messages
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)

mcp = MCPServer("Personal-MCP-Server")
for module in (datetime_tools, calculator_tools, notes_tools, weather_tools, search_tools):
    module.register(mcp)
notes_resources.register(mcp)
note_prompts.register(mcp)

if __name__ == "__main__":
    mcp.run()