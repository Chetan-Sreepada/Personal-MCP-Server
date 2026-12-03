<div align="center">

# 🔌 Personal-MCP-Server

**A standalone Model Context Protocol server with tools, resources and prompts**

[Features](#-core-features) · [Quickstart](#-quickstart) · [Architecture](#-architecture) · [Testing](#-testing)

![Python](https://img.shields.io/badge/Python-3.11+-blue?logo=python&logoColor=white)
![MCP SDK](https://img.shields.io/badge/MCP_SDK-v2-black)
![Transport](https://img.shields.io/badge/Transport-STDIO-green)
![Groq](https://img.shields.io/badge/Search-Groq-orange)

</div>

Personal-MCP-Server gives MCP-compatible AI apps a set of everyday capabilities: web search, weather, safe calculations and personal notes. It is built in Python with the official MCP SDK.

## ✨ Core Features

| Tool | Description |
|---|---|
| `get_current_datetime` | Current date, time and timezone |
| `calculate` | Safe math using Python's syntax tree, without `eval` |
| `search_web` | Web search through Groq's browser search |
| `get_weather` | Current weather from Open-Meteo |
| `save_note` | Save a note to a local JSON file |
| `read_notes` | Read or filter full notes |
| `list_notes` | List note IDs and titles |
| `delete_note` | Delete a note by ID |

**Resources:** `notes://all`, `notes://{note_id}`

**Prompts:** `summarize_notes`, `research_topic`

## 🏗 Architecture

```mermaid
flowchart LR
    C[MCP Client] <-->|JSON-RPC over STDIO| S[server.py]
    S --> T[Tools]
    S --> R[Resources]
    S --> P[Prompts]
    T --> SV[Services]
    R --> SV
    SV --> G[Groq API]
    SV --> W[Open-Meteo]
    SV --> N[(notes.json)]
```

## 🚀 Quickstart

Requires Python 3.11+. Node.js is needed only for MCP Inspector.

```powershell
git clone https://github.com/Chetan-Sreepada/Personal-MCP-Server.git
cd Personal-MCP-Server
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

Add your [Groq API key](https://console.groq.com/keys) to `.env`, then run the demo client:

```powershell
.\.venv\Scripts\python.exe client.py
```

## 🧪 Testing

```powershell
.\.venv\Scripts\python.exe -m tests.test_stage7
.\.venv\Scripts\python.exe raw_stdio_demo.py
npx.cmd -y @modelcontextprotocol/inspector .\.venv\Scripts\python.exe server.py
```

Test files `test_stage2` to `test_stage7` cover each build stage.

## 📁 Project Structure

```
├── server.py          # Entry point and registration
├── client.py          # Demo MCP client
├── raw_stdio_demo.py  # Raw JSON-RPC messages
├── tools/             # MCP tools
├── services/          # Storage and API logic
├── resources/         # MCP resources
├── prompts/           # MCP prompts
└── tests/             # Stage tests
```

## 🔒 Security

- API keys are read from `.env`, which Git ignores
- Calculator allows only numbers and math operators
- Tool inputs are validated

## 🙏 Credits

Weather data by [Open-Meteo.com](https://open-meteo.com/).