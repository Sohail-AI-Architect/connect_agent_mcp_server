"""Example client: OpenAI Agents SDK + Gemini + remote MCP server (Streamable HTTP).

This script demonstrates:
- connecting to an MCP server over HTTP
- fetching prompts from the MCP server at runtime
- running an agent with MCP tools available
"""

import asyncio

import rich
from agents import Runner

from my_config.gemini_config import (
    configure_tracing,
    connection,
    create_agent,
    get_default_mcp_server_url,
    mcp_server,
)


async def main() -> None:
    """Run a demo agent turn using MCP-provided prompts/tools."""
    try:
        configure_tracing()

        # MCP server URL is env-configurable (MCP_SERVER_URL). Default: local MCP server.
        connect = connection(get_default_mcp_server_url())
        async with mcp_server(connect) as server:
            # Prompts are fetched from MCP server (not hardcoded in app logic).
            get_prom = await server.get_prompt(
                "cal_prompt",
                {"n1": "500", "n2": "200", "sign": "subtract"},
            )
            get_sys_msg = await server.get_prompt("sys_prompt", {"field": "english"})

            sys_msg = get_sys_msg.messages[0].content.text
            prompt = get_prom.messages[0].content.text

            agent = create_agent(server, sys_msg)
            result = await Runner.run(
                agent,
                prompt,
                # Runtime context can be used by dynamic tool filtering.
                context={"age": 25, "role": "admin"},
            )
            print(result.final_output)

    except Exception as e:  # noqa: BLE001 - top-level demo guardrail for readable local errors
        # Keep demo errors readable for local runs.
        rich.print(f"[bold red]Error:[/bold red] {e}")


if __name__ == "__main__":
    asyncio.run(main())
