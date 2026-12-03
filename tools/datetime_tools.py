import logging
from datetime import datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from mcp.server import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

logger = logging.getLogger(__name__)


def get_current_datetime(timezone: str = "") -> dict[str, str]:
    """Get the current date, time and timezone.

    Args:
        timezone: Optional IANA name such as "Asia/Kolkata".
            Leave empty to use this computer's local timezone.
    """
    name = timezone.strip()
    if name:
        try:
            now = datetime.now(ZoneInfo(name))
        except (ZoneInfoNotFoundError, ValueError, OSError) as exc:
            logger.warning("Invalid timezone: %r", name)
            raise ToolError(f"Unknown timezone: {name}") from exc
    else:
        now = datetime.now().astimezone()

    return {
        "date": now.date().isoformat(),
        "time": now.strftime("%H:%M:%S"),
        "timezone": name or now.tzname() or "local",
        "utc_offset": now.strftime("%z"),
    }


def register(mcp: MCPServer) -> None:
    mcp.tool()(get_current_datetime)