"""Gemini + MCP configuration helpers.

Secrets are read from environment variables (or a local .env file) and are
never hardcoded. This module avoids crashing at import time when secrets are
missing so tests/smoke checks can import helpers safely.
"""

from __future__ import annotations

import os
from typing import Any

from agents import Agent, AsyncOpenAI, OpenAIChatCompletionsModel, set_tracing_disabled, set_tracing_export_api_key
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams
from decouple import config



def _env(name: str, default: str = "") -> str:
    # Prefer real environment variables, then python-decouple (.env).
    value = os.getenv(name)
    if value is not None and value != "":
        return value
    try:
        return str(config(name, default=default))
    except Exception:
        return default


def _as_bool(value: str | bool | None) -> bool:
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


def configure_tracing() -> None:
    """Configure OpenAI Agents tracing safely.

    - If TRACING_DISABLED is true, tracing is disabled.
    - If OPENAI_API_KEY is present, it is used for tracing export.
    - Otherwise tracing is disabled to avoid hard failure in local demos.
    """
    if _as_bool(_env("TRACING_DISABLED", "false")):
        set_tracing_disabled(True)
        return

    openai_key = _env("OPENAI_API_KEY", "")
    if openai_key:
        set_tracing_export_api_key(openai_key)
    else:
        set_tracing_disabled(True)


def build_gemini_model() -> OpenAIChatCompletionsModel:
    gemini_key = _env("GEMINI_API_KEY", "")
    base_url = _env("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    if not gemini_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and set your Gemini key."
        )

    gemini_client = AsyncOpenAI(api_key=gemini_key, base_url=base_url)
    return OpenAIChatCompletionsModel(openai_client=gemini_client, model="gemini-2.5-flash")


def connection(url: str | None = None) -> MCPServerStreamableHttpParams:
    """Build MCP Streamable HTTP connection params (env-configurable default)."""
    server_url = url or _env("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp/")
    return MCPServerStreamableHttpParams(url=server_url)


def mcp_server(connection_params: MCPServerStreamableHttpParams) -> MCPServerStreamableHttp:
    """Create an MCP Streamable HTTP server session wrapper."""
    return MCPServerStreamableHttp(
        params=connection_params,
        # Optional: enable context-aware tool filtering
        # tool_filter=dynamic_tool_func,
    )


def create_agent(server: MCPServerStreamableHttp, sys_prompt: str) -> Agent:
    """Create an OpenAI Agents SDK agent backed by Gemini and MCP tools."""
    return Agent(
        name="Assistant",
        instructions=sys_prompt,
        model=build_gemini_model(),
        mcp_servers=[server],
    )


# Backward-compatible names (used by existing scripts)
gemini_model = None


def get_default_mcp_server_url() -> str:
    return _env("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp/")
