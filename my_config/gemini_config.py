# # gemini_config.py
from agents.mcp import MCPServerStreamableHttp, MCPServerStreamableHttpParams, create_static_tool_filter
from dynamic_tool_function.dynamic_tool import dynamic_tool_func
from agents import (
    AsyncOpenAI,
    OpenAIChatCompletionsModel,
    Agent,
    set_tracing_export_api_key,
)
from decouple import config

# === Load API Keys ===
openai_key = config("OPENAI_API_KEY")
set_tracing_export_api_key(openai_key)

gemini_key = config("GEMINI_API_KEY")
base_url = config("GEMINI_BASE_URL")

# === Initialize Gemini Client ===
gemini_client = AsyncOpenAI(api_key=gemini_key, base_url=base_url)

gemini_model = OpenAIChatCompletionsModel(
    openai_client=gemini_client,
    model="gemini-2.5-flash",
)

# === MCP CONNECTION HELPERS ===
def connection(url):
    return MCPServerStreamableHttpParams(url=url)

def mcp_server(connection):
    return MCPServerStreamableHttp(
        params=connection,
        # tool_filter=dynamic_tool_func   # dynamic tool filter
        # static tool filter
        # create_static_tool_filter (allowed_tool_names=[],blocked_tool_names=["plus"])  
    )

# === AGENT CREATION ===
def create_agent(server,sys_prompt):
    agent = Agent(
        name="Assistant",
        instructions=sys_prompt,
        model=gemini_model,
        mcp_servers=[server],
    )
    return agent

