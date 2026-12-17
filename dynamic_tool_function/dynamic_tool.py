"""Dynamic MCP tool filter example.

This filter demonstrates runtime tool governance: the agent only sees tools
when the run context satisfies a condition.
"""

from __future__ import annotations

from typing import Any

from agents.mcp import ToolFilterContext


async def dynamic_tool_func(ctx: ToolFilterContext, tool: Any) -> bool:
    """Allow tools only when run context age > 20.

    The age key is guarded to avoid KeyError when context is missing/incomplete.
    """
    context = getattr(ctx.run_context, "context", None) or {}
    age = context.get("age")

    try:
        age_value = int(age)
    except (TypeError, ValueError):
        return False

    return age_value > 20
