import asyncio
import rich
from agents import Runner
from my_config.gemini_config import connection, mcp_server, create_agent


# === Define context data ===
# context ={"name": "Ali", "age": 28, "role": "developer"},



async def main():
    try:
        # === Setup MCP connection ===
        connect = connection("http://127.0.0.1:8000/mcp/")
        async with mcp_server(connect) as server:
            get_prom = await server.get_prompt("cal_prompt", {"n1":"500", "n2":"200", "sign":"subtract"})
            get_sys_msg = await server.get_prompt("sys_prompt", {"field":"english"})
            sys_msg = get_sys_msg.messages[0].content.text
             
            prompt = get_prom.messages[0].content.text
            agent = create_agent(server,sys_msg)
            res = await Runner.run(agent, prompt, context={"age": 25, "role":"admin"})
            print(res.final_output)




            # prompt = get_prom.messages[0].content.text
            # agent = create_agent(server)
            # res = await Runner.run(agent, prompt, context={"age": 25, "role":"admin"})
            # print(res.final_output)

            # get_prom = await server.list_prompts()
            # for item in get_prom.prompts:
            #     print(item.name)

            # === Create and run the agent ===
            # agent = create_agent(server)
            # result = await Runner.run(starting_agent=agent, input="1000 + 4000 = ?", context ={"name": "Ali", "age": 28, "role": "developer"})

            # rich.print(f"\n✅ Final Output: [bold green]{result.final_output}[/bold green]")

    except Exception as e:
        rich.print(f"[bold red]❌ Error:[/bold red] {e}")

if __name__ == "__main__":
    asyncio.run(main())
