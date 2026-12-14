"""Measure tool-call success rate and latency over STDIO.

Run from the project folder:  python scripts/measure.py [--runs 20] [--search-runs 5]
Notes go to a temporary file, so your real notes are not touched.
"""
import argparse
import asyncio
import math
import os
import statistics
import sys
import tempfile
import time
from pathlib import Path

from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client

ROOT = Path(__file__).resolve().parent.parent


async def main(runs: int, search_runs: int) -> None:
    samples: dict[str, list[tuple[bool, float]]] = {}
    first_error: dict[str, str] = {}

    async def measure(client, name, args):
        start = time.perf_counter()
        note = None
        try:
            result = await client.call_tool(name, args, read_timeout_seconds=90)
            ok = not result.is_error
            note = result.structured_content if ok else None
            error = "" if ok else result.content[0].text
        except Exception as exc:  # timeouts and protocol errors count as failures
            ok, error = False, f"{type(exc).__name__}: {exc}"
        samples.setdefault(name, []).append((ok, (time.perf_counter() - start) * 1000))
        if not ok:
            first_error.setdefault(name, error)
        return note

    with tempfile.TemporaryDirectory() as folder:
        params = StdioServerParameters(
            command=sys.executable,
            args=[str(ROOT / "server.py")],
            env={**os.environ, "NOTES_FILE": str(Path(folder) / "notes.json")},
        )
        with open(os.devnull, "w") as quiet:
            async with Client(stdio_client(params, errlog=quiet)) as client:
                for _ in range(runs):
                    await measure(client, "get_current_datetime", {"timezone": "Asia/Kolkata"})
                    await measure(client, "calculate", {"expression": "(2+3)*4"})
                    note = await measure(client, "save_note", {"title": "bench", "content": "x"})
                    await measure(client, "list_notes", {})
                    await measure(client, "read_notes", {"query": "bench"})
                    if note:
                        await measure(client, "delete_note", {"note_id": note["id"]})
                    await measure(client, "get_weather", {"city": "Hyderabad"})
                for _ in range(search_runs):
                    await measure(client, "search_web", {"query": "Model Context Protocol"})
                    await asyncio.sleep(3)  # stay under rate limits; not timed

    def row(label, data):
        times = sorted(t for _, t in data)
        p95 = times[math.ceil(0.95 * len(times)) - 1]  # nearest-rank
        passed = sum(ok for ok, _ in data)
        print(f"{label:22}{len(data):>6}{passed / len(data):>10.1%}"
              f"{statistics.mean(times):>11.1f}{p95:>11.1f}")

    print(f"{'tool':22}{'calls':>6}{'success':>10}{'avg ms':>11}{'p95 ms':>11}")
    for name, data in samples.items():
        row(name, data)
    row("ALL", [s for data in samples.values() for s in data])
    for name, error in first_error.items():
        print(f"First failure of {name}: {error}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, default=20)
    parser.add_argument("--search-runs", type=int, default=5)
    options = parser.parse_args()
    asyncio.run(main(options.runs, options.search_runs))