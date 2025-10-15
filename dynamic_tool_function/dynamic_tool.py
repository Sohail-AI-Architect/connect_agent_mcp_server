from agents.mcp import ToolFilterContext

async def dynamic_tool_func(ctx:ToolFilterContext,tool) -> bool:
    # print("agent -->\n", ctx.agent.name)
    # print("ctx -->\n", ctx.run_context.context["age"])
    print("tool ---> \n", tool)
    if ctx.run_context.context["age"] > 20:
        return True
    return False