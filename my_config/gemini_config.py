"""Gemini + MCP configuration helpers.

Secrets are read from environment variables (or a local .env file) and are
never hardcoded. This module avoids crashing at import time when secrets are
missing so tests/smoke checks can import helpers safely.
"""

from __future__ import annotations

import os
from typing import Any

from agents import (
    Agent,
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
    set_tracing_export_api_key,
)
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams
from decouple import config


def _env(name: str, default: str = "") -> str:
    """Read config from OS env first, then .env (python-decouple), then default."""
    value = os.getenv(name)
    if value is not None and value != "":
        return value
    try:
        return str(config(name, default=default))
    except Exception:  # noqa: BLE001 - fallback to default when config source is unavailable
        return default


def _as_bool(value: str | bool | None) -> bool:
    """Parse common truthy env values ("1/true/yes/on")."""
    if isinstance(value, bool):
        return value
    return str(value or "").strip().lower() in {"1", "true", "yes", "on"}


def configure_tracing() -> None:
    """Configure OpenAI Agents tracing safely.

    Why: local demos should not crash when tracing keys are absent.
    - If TRACING_DISABLED is true, tracing is disabled.
    - If OPENAI_API_KEY is present, it is used for tracing export.
    - Otherwise tracing is disabled.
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
    """Build a Gemini-backed chat model client for the OpenAI Agents SDK."""
    gemini_key = _env("GEMINI_API_KEY", "")
    base_url = _env("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/")
    if not gemini_key:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and set your Gemini key."
        )

    gemini_client = AsyncOpenAI(api_key=gemini_key, base_url=base_url)
    return OpenAIChatCompletionsModel(openai_client=gemini_client, model="gemini-2.5-flash")


def connection(url: str | None = None) -> MCPServerStreamableHttpParams:
    """Build MCP Streamable HTTP connection params (env-configurable).

    Args:
        url: Optional explicit MCP server URL. Falls back to MCP_SERVER_URL env.
    """
    server_url = (url or _env("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp/")).strip()
    if not server_url:
        raise ValueError("MCP server URL is empty. Set MCP_SERVER_URL or pass a URL.")
    if not server_url.startswith(("http://", "https://")):
        raise ValueError("MCP server URL must start with http:// or https://")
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


# Backward-compatible name (older scripts may import this symbol).
gemini_model: Any = None


def get_default_mcp_server_url() -> str:
    """Return the configured MCP server URL (or local default)."""
    return _env("MCP_SERVER_URL", "http://127.0.0.1:8000/mcp/")
