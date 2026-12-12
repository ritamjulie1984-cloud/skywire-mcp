"""Terminal chat client for MCPAgent with conversation memory.

Uses Groq's gpt-oss-120b via mcp_use to call tools on an MCP weather server.
"""

import asyncio
import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from mcp_use import MCPAgent, MCPClient

async def run_memory_chat():
    """Run an interactive chat using MCPAgent's built-in conversation memory.

    Commands: 'exit' or 'quit' ends the chat; 'clear' resets the history.
    """
    server_dir = Path(__file__).resolve().parent    
    load_dotenv(dotenv_path=server_dir / ".env")
    if not os.getenv("GROQ_API_KEY"):
        raise RuntimeError("GROQ_API_KEY not found in server/.env")

    config_file = str(server_dir / "weather.json")

    client = MCPClient.from_config_file(config_file)
    llm = ChatGroq(model="openai/gpt-oss-120b")
    agent = MCPAgent(llm=llm, client=client, max_steps=15, memory_enabled=True)

    print("\n===== Interactive MCP Chat =====")
    print("Type 'exit' or 'quit' to end the conversation")
    print("Type 'clear' to clear conversation history")
    print("================================\n")

    try:
        while True:
            user_input = input("\nYou: ")

            if user_input.lower() in ["exit", "quit"]:
                print("Ending conversation...")
                break

            if user_input.lower() == "clear":
                agent.clear_conversation_history()
                print("Conversation history cleared.")
                continue

            print("\nAssistant: ", end="", flush=True)
            try:
                response = await agent.run(user_input)
                print(response)
            except Exception as e:
                print(f"\nError: {e}")
    finally:
        if client and client.sessions:
            await client.close_all_sessions()


if __name__ == "__main__":
    asyncio.run(run_memory_chat())
