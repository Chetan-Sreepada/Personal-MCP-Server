import logging
from typing import Any

import httpx
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from services import weather_service

logger = logging.getLogger(__name__)


async def get_weather(city: str) -> dict[str, Any]:
    """Get the current weather for a city.

    Args:
        city: City name only, for example "Hyderabad".
    """
    name = city.strip()
    if not 2 <= len(name) <= 100:
        raise ToolError("City name must be 2 to 100 characters")

    try:
        result = await weather_service.fetch_weather(name)
    except (httpx.HTTPError, ValueError, KeyError) as exc:
        logger.error("Weather request failed: %s", exc)
        raise ToolError("Weather service is unavailable. Try again.") from exc

    if result is None:
        raise ToolError(f"City not found: {name}")
    return result


def register(mcp: MCPServer) -> None:
    mcp.tool()(get_weather)