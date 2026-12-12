# Skywire MCP Weather Chatbot

A terminal-based weather chatbot that connects a Groq-powered LangChain chat model to a local Model Context Protocol (MCP) weather server using **mcp-use**.

The project demonstrates how an MCP host/client workflow can discover and call tools exposed by a Python MCP server, while a conversational agent coordinates the interaction with an LLM.

> **Project scope:** This repository documents the terminal chatbot implementation. It does not include the separate AutoGen/Notion exercise or the later experimental SSE/Docker server project from the learning notes.

## Key capabilities

- Interactive command-line chat experience.
- Groq LLM integration through LangChain's `ChatGroq` integration (`langchain-groq`).
- MCP host/client orchestration through the open-source `mcp-use` library.
- Local weather MCP server implemented in Python with FastMCP.
- MCP server configuration managed through `server/weather.json`.
- Multi-turn conversation memory in the MCP agent.
- Weather-alert retrieval through the server's exposed MCP tools. The `get_alerts` tool was exercised during the documented test run.

## Technology stack

| Area | Technology |
|---|---|
| Language | Python |
| MCP server | Model Context Protocol Python SDK / FastMCP |
| MCP host and client integration | `mcp-use` |
| LLM provider | Groq |
| LLM framework integration | LangChain `ChatGroq` via `langchain-groq` |
| Environment and dependency management | `uv` |
| Configuration and secrets | JSON configuration and environment variables (`python-dotenv`) |

## Architecture at a glance

```mermaid
flowchart TD
    U[User] --> T[Terminal chatbot\nserver/client.py]
    T --> A[MCPAgent\nfrom mcp-use]
    A <--> L[Groq chat model\nChatGroq / langchain-groq]
    A --> C[MCPClient\nfrom mcp-use]
    C --> J[server/weather.json\nMCP server configuration]
    C <-->|MCP over local STDIO| S[server/weather.py\nFastMCP weather server]
    S --> W[Weather data service]
    W --> S
    S --> C
    C --> A
    A --> T
    T --> U
```

For more detail, see [Architecture](docs/ARCHITECTURE.md). For setup and run instructions, see [Development Guide](docs/DEVELOPMENT.md).

## Repository layout

```text
skywire-mcp/
├── server/
│   ├── .env.example       # Safe template for the Groq API key
│   ├── client.py          # Interactive mcp-use chatbot
│   ├── weather.json       # MCP server launch/connection configuration
│   └── weather.py         # FastMCP weather server and tools
├── docs/
│   ├── ARCHITECTURE.md
│   └── DEVELOPMENT.md
├── .gitignore
├── .python-version
├── main.py
├── pyproject.toml
├── README.md
└── uv.lock
```

`main.py` is retained from the project scaffold. The primary chatbot entry point is `server/client.py`.

## Prerequisites

- Windows, macOS, or Linux.
- A Python version compatible with `.python-version` and `pyproject.toml`.
- [`uv`](https://docs.astral.sh/uv/) installed and available on `PATH`.
- A Groq API key.
- Network access for the weather data source used by `server/weather.py`.

## Quick start (Windows CMD)

Run these commands from the repository root (the folder containing `pyproject.toml`).

### 1. Install the project dependencies

```cmd
uv sync
```

The project uses `pyproject.toml` and `uv.lock` for dependency management; a separate `requirements.txt` is not needed for this setup.

### 2. Create your local environment file

```cmd
copy server\.env.example server\.env
notepad server\.env
```

Set your real key in `server/.env`:

```dotenv
GROQ_API_KEY=replace_with_your_groq_api_key
```

Save the file. Keep `server/.env` local; it must never be committed to GitHub.

### 3. Check the MCP server configuration

Open the configuration:

```cmd
notepad server\weather.json
```

The configuration tells `mcp-use` how to launch or connect to the weather MCP server. If it contains an absolute `--directory` path from the original development machine, update that value to the absolute path of your local repository folder. The configured command should launch `server/weather.py` through `uv`.

### 4. Start the chatbot

```cmd
uv run server/client.py
```

The terminal chatbot accepts natural-language requests. The documented interaction supports:

- `exit` or `quit` to end the conversation.
- `clear` to clear the current conversation history.

Example request:

```text
You: Provide me with weather alerts for Leavenworth in Washington.
```

The model decides whether to call an available MCP tool, receives the tool result, and produces a natural-language response.

## Validate the MCP server independently

The learning notes document testing the weather server with MCP Inspector:

```cmd
uv run mcp dev server/weather.py
```

MCP Inspector can be used to confirm that the server starts and that its tools are discoverable. The `get_alerts` tool was specifically checked during the documented test. Node.js may be required by the Inspector tooling on your machine.

Stop the Inspector/server process with `Ctrl+C` before launching the terminal chatbot in a separate terminal session.

## Configuration and security

- Store the real Groq key only in `server/.env`.
- Commit `server/.env.example`, which must contain placeholders only.
- Do not commit `.env`, API keys, access tokens, passwords, virtual environments, or Python cache files.
- The root `.gitignore` should exclude `.env` and `.venv/` while allowing `.env.example`.
- Before every upload, inspect the staged/selected files and confirm that no secret file is included.

See [Development Guide](docs/DEVELOPMENT.md) for additional setup checks and troubleshooting.

## GitHub topics

`mcp` · `mcp-use` · `python` · `groq` · `langchain` · `chatbot` · `uv`

## Learning references

- [Model Context Protocol documentation](https://modelcontextprotocol.io/docs/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [mcp-use](https://github.com/mcp-use/mcp-use)
- [Groq documentation](https://console.groq.com/docs)
- [LangChain Groq integration](https://python.langchain.com/docs/integrations/chat/groq/)
- [uv documentation](https://docs.astral.sh/uv/)

## Current limitations

- The application is a local terminal chatbot; a hosted web interface is not part of this repository's documented scope.
- The MCP server configuration may require a machine-specific path adjustment after cloning.
- Docker packaging and the separate SSE/HTTP transport experiment are not included in this repository's current project scope.
