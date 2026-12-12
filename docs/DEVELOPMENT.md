# Development Guide

This guide describes how to prepare, configure, run, and troubleshoot the local terminal chatbot on Windows. Commands are written for **Command Prompt (CMD)**.

## 1. Prerequisites

- Python compatible with the repository's `.python-version` and `pyproject.toml`.
- `uv` installed and available from CMD.
- A Groq API key.
- Network access required by the weather service used in `server/weather.py`.

Check the tools:

```cmd
python --version
uv --version
```

## 2. Get the project ready

Open CMD and change to the folder where you want the repository:

```cmd
cd /d C:\path\to\your\projects
git clone https://github.com/ritamjulie1984-cloud/skywire-mcp.git
cd skywire-mcp
```

If you already have a local copy, change directly to that repository root instead. The repository root is the directory containing `pyproject.toml`.

Install the locked dependencies:

```cmd
uv sync
```

`pyproject.toml` declares the project dependencies and `uv.lock` records the resolved dependency set. Use `uv sync` rather than creating a separate `requirements.txt` for this project.

## 3. Configure the Groq API key

Create a local `.env` file from the committed template:

```cmd
copy server\.env.example server\.env
notepad server\.env
```

Set the key:

```dotenv
GROQ_API_KEY=replace_with_your_groq_api_key
```

Save and close Notepad. Do not add the real value to source code, `weather.json`, screenshots, documentation, or Git commits.

The chatbot notes use `python-dotenv` to load environment variables and the `GROQ_API_KEY` variable for the Groq integration.

## 4. Review the MCP server configuration

Open:

```cmd
notepad server\weather.json
```

The JSON file is the MCP client configuration. It uses `uv` with `--directory .` to launch `server/weather.py`. The relative directory avoids a machine-specific absolute path, so you do not need to edit this file after cloning.

**Run the chatbot from the repository root** (the directory containing `pyproject.toml`). The `.` in the server configuration is resolved from the current working directory:

```cmd
cd /d C:\\path\\to\\skywire-mcp
```

Do not place API credentials in this JSON file.

## 5. Run the terminal chatbot

From the repository root:

```cmd
uv run server/client.py
```

Use natural language to ask weather questions. The documented client accepts:

| Input | Behaviour |
|---|---|
| `exit` or `quit` | Ends the chat loop. |
| `clear` | Clears the current conversation history. |

Example:

```text
You: Get active weather alerts for California.
```

The agent may call an MCP weather tool and use its result to formulate the response.

## 6. Validate the server with MCP Inspector

To test the server independently, run:

```cmd
uv run mcp dev server/weather.py
```

MCP Inspector opens a developer interface for connecting to and testing the server. The learning notes specifically record validation of `get_alerts`.

Node.js may be needed by the Inspector launcher. Stop the Inspector process with `Ctrl+C` when finished.

## 7. Troubleshooting checklist

### `uv` is not recognized

Install `uv` using the official installation instructions, then close and reopen CMD. Confirm with `uv --version`.

### Groq API key is missing

- Confirm that `server/.env` exists.
- Confirm the variable is spelled exactly `GROQ_API_KEY`.
- Confirm that the file contains the real key locally and that the key has not been placed in `.env.example`.
- Restart the chatbot after changing the environment file.

### The MCP server does not start

- Confirm that `server/weather.py` exists.
- Run the chatbot from the repository root and confirm that `server/weather.json` uses `--directory` with `.` and launches `server/weather.py` through `uv`.
- Run the Inspector command to isolate server startup issues.

### The agent cannot discover or call weather capabilities

- Confirm the server starts successfully in MCP Inspector.
- Check that the MCP client configuration points to the correct server file.
- Review the terminal logs for connection and tool-discovery errors.

### The chatbot starts but a weather query fails

- Check network connectivity and any external weather-service requirements in `server/weather.py`.
- Review the tool's required arguments and returned error details.
- Confirm that the selected Groq model configured in `server/client.py` is available to the API key and account.

## 8. Before committing changes

From the repository root, inspect the files you intend to upload. At a minimum, verify that these are not committed:

- `server/.env`
- Any other `.env` file containing secrets
- `.venv/` or another virtual environment
- `__pycache__/` and compiled Python files

The committed `server/.env.example` must contain placeholders only. The root `.gitignore` should keep real environment files and virtual environments out of version control.
