import asyncio
import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import Client  # noqa: E402

from server import mcp  # noqa: E402


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    """Never touch real notes or a real API key."""
    monkeypatch.setenv("NOTES_FILE", str(tmp_path / "notes.json"))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    monkeypatch.delenv("GROQ_SEARCH_MODEL", raising=False)


def with_client(action):
    async def run():
        async with Client(mcp) as client:
            return await action(client)

    return asyncio.run(run())


@pytest.fixture
def call():
    def _call(name, args=None):
        return with_client(lambda c: c.call_tool(name, args or {}))

    return _call


@pytest.fixture
def client_do():
    return with_client