# Architecture

## 1. Overview

Skywire MCP Weather Chatbot is a local, terminal-based agent application. It uses `mcp-use` to connect an LLM-powered agent to a Python weather MCP server. The LLM integration is provided by LangChain's `ChatGroq` wrapper for Groq.

The implementation keeps the conversational client separate from the weather capability provider:

- `server/client.py` hosts the interactive chat loop and agent setup.
- `server/weather.json` describes the MCP server process that the client should launch or connect to.
- `server/weather.py` implements the weather MCP server using FastMCP.

## 2. Component responsibilities

| Component | Responsibility |
|---|---|
| Terminal user | Enters natural-language weather questions and reads responses. |
| `client.py` | Loads environment settings, configures the MCP client and Groq-backed agent, and manages the interactive conversation loop. |
| `MCPAgent` (`mcp-use`) | Coordinates the LLM and available MCP capabilities; chooses tools when needed and manages the agent's conversation memory. |
| `ChatGroq` (`langchain-groq`) | Connects the agent to the configured Groq chat model. |
| `MCPClient` (`mcp-use`) | Reads the server configuration and manages the MCP connection/session. |
| `weather.json` | Tells the client how to start or connect to the weather MCP server. |
| `weather.py` | Exposes weather functionality as MCP server capabilities using FastMCP. |
| Weather data service | Supplies the underlying weather information requested by the server implementation. |

## 3. Request lifecycle

1. The user enters a weather question in the terminal.
2. The chatbot passes the request and the available MCP capabilities to the agent.
3. The Groq chat model determines whether a tool call is appropriate.
4. When a tool is required, the agent asks the MCP client to invoke the selected capability on the weather server.
5. The FastMCP server performs the operation against the configured weather data source and returns the result.
6. The agent supplies the result to the LLM, which generates the user-facing answer.
7. The terminal client displays the answer and continues the conversation. The documented client enables agent memory for follow-up turns during the chat session.

## 4. Logical component flow

```mermaid
sequenceDiagram
    actor User
    participant CLI as server/client.py
    participant Agent as MCPAgent (mcp-use)
    participant LLM as ChatGroq (Groq)
    participant Client as MCPClient (mcp-use)
    participant Server as server/weather.py (FastMCP)
    participant Data as Weather data service

    User->>CLI: Ask a weather question
    CLI->>Agent: Submit question
    Agent->>Client: Discover/use configured MCP capabilities
    Client->>Server: MCP session (local STDIO)
    Agent->>LLM: Question + available tool context
    LLM-->>Agent: Answer plan / tool request
    Agent->>Client: Invoke selected MCP tool
    Client->>Server: tools/call
    Server->>Data: Request weather information
    Data-->>Server: Weather data
    Server-->>Client: Tool result
    Client-->>Agent: Tool result
    Agent->>LLM: Tool result + conversation context
    LLM-->>Agent: Final response
    Agent-->>CLI: Response
    CLI-->>User: Display answer
```

The sequence is a logical view of the documented flow; exact internal scheduling and request details are handled by `mcp-use`, LangChain, and the MCP SDK.

## 5. Why `mcp-use` is present

MCP is the protocol used for communication between an MCP client and an MCP server. `mcp-use` is a separate third-party library used by this project to provide the host/client-side agent integration. It is not itself the MCP protocol.

In this implementation, `mcp-use` provides the `MCPClient` and `MCPAgent` objects used by `client.py`. The agent integrates the discovered MCP capabilities with the Groq-backed LangChain model.

## 6. Transport and server launch

The weather server is launched locally through `uv` over standard input/output (STDIO). The launch configuration is maintained in `server/weather.json`; it invokes `uv` with `--directory .` and then runs `server/weather.py`.

The `.` directory is relative to the current working directory of the chatbot process. Therefore, start the chatbot from the repository root (the folder containing `pyproject.toml`) so the configured command resolves the server script correctly. No developer-specific absolute path needs to be edited after cloning.

## 7. Observed test evidence

Record the following validation steps:

- `uv run server/weather.py` was used to open the server in MCP Inspector.
- The `get_alerts` capability was checked in MCP Inspector.
- `uv run server/client.py` was used to launch the interactive chatbot.
- A weather-alert request for California was submitted and the agent selected `get_alerts` with the state code `CA`, received a result from the MCP server, and produced a response.

These are the specific behaviours documented in the notes; consult the current source files for the exact tool schema and supported inputs.
