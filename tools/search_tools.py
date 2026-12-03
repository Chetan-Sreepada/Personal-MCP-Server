import logging

import groq
from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from services import search_service

logger = logging.getLogger(__name__)


async def search_web(query: str) -> dict[str, str]:
    """Search the internet and return relevant results with sources.

    Args:
        query: What to search for.
    """
    text = query.strip()
    if not 2 <= len(text) <= 300:
        raise ToolError("Query must be 2 to 300 characters")

    try:
        answer = await search_service.search(text)
    except ValueError as exc:
        raise ToolError(str(exc)) from exc
    except groq.AuthenticationError as exc:
        raise ToolError("Groq rejected the API key") from exc
    except groq.RateLimitError as exc:
        raise ToolError("Groq rate limit reached. Try again later.") from exc
    except groq.GroqError as exc:
        logger.error("Groq search failed: %s", exc)
        raise ToolError(f"Search failed: {type(exc).__name__}") from exc

    return {"query": text, "results": answer}


def register(mcp: MCPServer) -> None:
    mcp.tool()(search_web)