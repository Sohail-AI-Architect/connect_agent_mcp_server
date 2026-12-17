# Connect Agent to MCP Server

Connect **OpenAI Agents SDK** agents to an **MCP (Model Context Protocol)** server over **Streamable HTTP**, using **Gemini 2.5 Flash** as the reasoning model.

[![CI](https://github.com/Sohail-AI-Architect/connect_agent_mcp_server/actions/workflows/ci.yml/badge.svg)](https://github.com/Sohail-AI-Architect/connect_agent_mcp_server/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![MCP](https://img.shields.io/badge/MCP-Streamable%20HTTP-6E56CF)](https://modelcontextprotocol.io/)
[![OpenAI Agents SDK](https://img.shields.io/badge/OpenAI%20Agents%20SDK-0.3.3%2B-412991)](https://openai.github.io/openai-agents-python/)
[![Gemini](https://img.shields.io/badge/Gemini-2.5%20Flash-4285F4?logo=google&logoColor=white)](https://deepmind.google/technologies/gemini/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

> **Client-side reference implementation.** This repo is the agent/MCP client. **Bring your own MCP server** (with the prompts/tools you want to expose).

## What this project demonstrates

- **MCP-over-HTTP agent wiring**: connects to an MCP server using `MCPServerStreamableHttp`.
- **Runtime prompts from MCP**: fetches `sys_prompt` and `cal_prompt` from the MCP server at runtime (not hardcoded in app logic).
- **Runtime tools from MCP**: the agent uses tools exposed by the MCP server.
- **Gemini + OpenAI Agents SDK**: Gemini 2.5 Flash is used through an OpenAI-compatible client.
- **Dynamic tool filtering**: optional context-aware tool governance (allow/deny tools by run context).

## Screenshots

| Architecture | Smoke check (local) |
|---|---|
| ![Architecture flow](docs/screenshots/architecture.png) | ![Terminal smoke test](docs/screenshots/terminal-smoke.png) |

## Architecture

```mermaid
flowchart LR
    subgraph MCP["MCP Server (Streamable HTTP) - bring your own"]
        P1["Prompt: sys_prompt"]
        P2["Prompt: cal_prompt"]
        T["Tools"]
    end

    subgraph APP["connect_agent_mcp_server (this repo)"]
        C["MCPServerStreamableHttp"]
        A["OpenAI Agents SDK Agent"]
        R["Runner.run()"]
        F["Dynamic tool filter (optional)"]
    end

    G["Gemini 2.5 Flash<br/>OpenAI-compatible endpoint"]

    P1 --> C
    P2 --> C
    T <--> C
    C --> A
    G --> A
    F -. filters tools .-> A
    A --> R
    R --> O["Final output"]
```

## Project structure

```text
connect_agent_mcp_server/
├── main.py                          # Entry point: connects to MCP, fetches prompts, runs agent
├── my_config/
│   └── gemini_config.py             # Env config, Gemini client/model, MCP helpers, agent factory
├── dynamic_tool_function/
│   └── dynamic_tool.py              # Context-aware tool filter (optional)
├── tests/
│   └── test_smoke.py                # Smoke tests (no API keys/network required)
├── docs/screenshots/                # README screenshots
├── .env.example                     # Placeholder env template
├── pyproject.toml
└── uv.lock
```

## Requirements

- Python 3.11+
- `uv` (recommended) or `pip`
- A running **MCP server** (Streamable HTTP) exposing:
  - prompt: `sys_prompt` (arg: `field`)
  - prompt: `cal_prompt` (args: `n1`, `n2`, `sign`)
  - the tools your agent should use
- Gemini API key (and optional OpenAI key for tracing export)

## Setup (uv)

```bash
git clone https://github.com/Sohail-AI-Architect/connect_agent_mcp_server.git
cd connect_agent_mcp_server
uv sync
```

## Environment configuration

Copy the template and set **placeholders locally** (never commit real keys):

```bash
cp .env.example .env
```

`.env.example`:

```dotenv
OPENAI_API_KEY=
GEMINI_API_KEY=
GEMINI_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
MCP_SERVER_URL=http://127.0.0.1:8000/mcp/

# Optional: set to true to disable OpenAI Agents tracing export
TRACING_DISABLED=false
```

### Security notes
- Secrets are **env-only** (`.env` is gitignored). Never commit API keys.
- `TRACING_DISABLED=true` disables tracing export.
- If tracing is enabled, OpenAI tracing export uses `OPENAI_API_KEY`.
- Only connect to MCP servers you trust; tool calls can have side effects.

## Run

Start your MCP server first, then:

```bash
uv run main.py
```

The default demo fetches prompts from MCP and runs a sample calculation prompt with context `{"age": 25, "role": "admin"}`.

## Dynamic tool filter example

`dynamic_tool_function/dynamic_tool.py` includes a context-aware filter:

```python
async def dynamic_tool_func(ctx: ToolFilterContext, tool) -> bool:
    context = getattr(ctx.run_context, "context", None) or {}
    age = context.get("age")
    try:
        age_value = int(age)
    except (TypeError, ValueError):
        return False
    return age_value > 20
```

Enable it in `my_config/gemini_config.py` by passing `tool_filter=dynamic_tool_func` to `MCPServerStreamableHttp(...)`.

## Verified checks (CI)

GitHub Actions runs:
- `python -m compileall main.py my_config dynamic_tool_function tests`
- `ruff check .`
- `pytest -q`

Local (when deps installed):

```bash
python -m compileall main.py my_config dynamic_tool_function tests
ruff check .
pytest -q
```

## Limitations (intentional)
- This repo is the **client side only** (no bundled MCP server).
- The sample prompt names/args are demo-oriented; point to your own MCP server and prompts.
- Tracing/model/provider settings are minimal by design for readability.

## License

MIT — see [LICENSE](LICENSE).
