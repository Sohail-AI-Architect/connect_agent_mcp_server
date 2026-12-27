# Connect Agent MCP Server (OpenAI Agents SDK + Gemini)

[![CI](https://github.com/Sohail-AI-Architect/connect_agent_mcp_server/actions/workflows/ci.yml/badge.svg)](https://github.com/Sohail-AI-Architect/connect_agent_mcp_server/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-111827?style=for-the-badge)](https://modelcontextprotocol.io/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](./LICENSE)

A reference client that connects an **OpenAI Agents SDK** agent (backed by **Gemini**) to an external **MCP server** over **Streamable HTTP** — including runtime prompt fetching and dynamic tool filtering.

## What to try

Read the tool definitions before connecting the client. Compare the arguments the agent supplies with the structured result returned by the server.

[Inspect CI runs](https://github.com/Sohail-AI-Architect/connect_agent_mcp_server/actions)

## What It Solves

**Problem:** AI agents often hardcode prompts/tools and tightly couple model logic to one backend.

**Solution:** This project shows a cleaner pattern: connect to an MCP server at runtime, fetch prompts from the server, expose MCP tools to the agent, and apply context-aware tool filtering for safer execution.

## Key Capabilities

| Capability | What it does | Where |
|---|---|---|
| MCP HTTP connection | Connects to an MCP server via `MCP_SERVER_URL` (Streamable HTTP) | `my_config/gemini_config.py` |
| Runtime prompt fetch | Loads prompts (`cal_prompt`, `sys_prompt`) from MCP server at runtime | `main.py` |
| Agent + MCP tools | Runs OpenAI Agents SDK agent with Gemini model + MCP server tools | `my_config/gemini_config.py`, `main.py` |
| Dynamic tool filtering | Allows/blocks tools based on runtime context (example: `age > 20`) | `dynamic_tool_function/dynamic_tool.py` |
| Safe config/tracing | Env-based secrets/config; tracing disabled safely when key missing | `my_config/gemini_config.py`, `.env.example` |

## Architecture

```mermaid
flowchart LR
  U[Developer / Client App] --> AG[OpenAI Agents SDK Agent\n(Gemini model)]
  AG -->|Streamable HTTP| MCP[MCP Server]
  MCP --> P[Prompts]
  MCP --> T[Tools]
  AG --> F[Dynamic Tool Filter\ncontext-aware]
  F --> T
  AG --> R[Final Response]
```

## Screenshots

| Architecture | Terminal Smoke |
|---|---|
| ![Architecture](docs/screenshots/architecture.png) | ![Terminal smoke](docs/screenshots/terminal-smoke.png) |

<details>
<summary>Blank configuration checklist</summary>

Copy only the settings you need into local environment files. Keep credentials outside Git.

| Template | Variable | Local value |
| --- | --- | --- |
| [.env.example](.env.example) | `OPENAI_API_KEY` | |
| [.env.example](.env.example) | `GEMINI_API_KEY` | |
| [.env.example](.env.example) | `GEMINI_BASE_URL` | |
| [.env.example](.env.example) | `MCP_SERVER_URL` | |
| [.env.example](.env.example) | `TRACING_DISABLED` | |

</details>

## Quick Start

```bash
# 1) Clone
git clone https://github.com/Sohail-AI-Architect/connect_agent_mcp_server.git
cd connect_agent_mcp_server

# 2) Install (uv recommended)
uv sync

# 3) Configure env
cp .env.example .env
# set GEMINI_API_KEY and (optionally) MCP_SERVER_URL
```

Run the demo:

```bash
uv run python main.py
```

## MCP Client / Claude Desktop Config Snippet (example)

Use this as a reference when wiring an MCP server in MCP-compatible clients (adjust command/path/server as needed):

```json
{
  "mcpServers": {
    "my-mcp-server": {
      "url": "http://127.0.0.1:8000/mcp/"
    }
  }
}
```

> This repo is a **client-side agent demo** that connects to an MCP server URL. If your MCP server runs locally, start it first and then run `main.py`.

## Environment Variables

See `.env.example` (placeholders only):

- `GEMINI_API_KEY` (required for live model calls)
- `GEMINI_BASE_URL` (optional)
- `MCP_SERVER_URL` (optional, defaults to local MCP server)
- `OPENAI_API_KEY` (optional, tracing export)
- `TRACING_DISABLED` (optional)

## Testing / CI

```bash
uv run pytest -q
uv run ruff check .
python -m compileall main.py my_config dynamic_tool_function tests
```

CI runs compileall, Ruff, and pytest (`.github/workflows/ci.yml`).

> Note: on this machine Python was not installed locally, so local execution was not run here; CI/config checks were kept intact.

## Security Notes

- No secrets hardcoded; env vars / `.env` only.
- `.env.example` contains placeholders only.
- Tracing is disabled safely when no tracing key is configured.

## License

MIT — see [LICENSE](./LICENSE).
