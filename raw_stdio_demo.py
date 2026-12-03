import json
import subprocess
import sys
from pathlib import Path

SERVER = Path(__file__).resolve().parent / "server.py"


def send(process, message: dict) -> None:
    print("\n--> SENT:", json.dumps(message))
    process.stdin.write(json.dumps(message) + "\n")
    process.stdin.flush()


def receive(process) -> None:
    line = process.stdout.readline()
    if not line:
        raise RuntimeError("Server closed the connection")
    print("<-- RECEIVED:", json.dumps(json.loads(line))[:600])


process = subprocess.Popen(
    [sys.executable, str(SERVER)],
    stdin=subprocess.PIPE,
    stdout=subprocess.PIPE,
    text=True,
    encoding="utf-8",
)

try:
    send(process, {
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "raw-demo", "version": "1.0"},
        },
    })
    receive(process)

    send(process, {"jsonrpc": "2.0", "method": "notifications/initialized"})

    send(process, {
        "jsonrpc": "2.0", "id": 2, "method": "tools/call",
        "params": {"name": "calculate", "arguments": {"expression": "2 + 3"}},
    })
    receive(process)
finally:
    process.terminate()
    process.wait(timeout=5)