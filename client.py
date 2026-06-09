import asyncio
import os
from dotenv import load_dotenv
from openai import AsyncAzureOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import RequestContext
from mcp.types import (
    CreateMessageRequestParams,
    CreateMessageResult,
    TextContent,
    SamplingMessage,
    LoggingMessageNotificationParams,
)

load_dotenv()

azure_client = AsyncAzureOpenAI(
    api_key=os.environ["AZURE_OPENAI_API_KEY"],
    api_version=os.environ.get("AZURE_OPENAI_API_VERSION", "2024-12-01-preview"),
    azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
)
model = os.environ.get("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")

server_params = StdioServerParameters(
    command="uv",
    args=["run", "server.py"],
)


async def chat(input_messages: list[SamplingMessage], max_tokens=4000):
    messages = []
    for msg in input_messages:
        if msg.role == "user" and msg.content.type == "text":
            content = (
                msg.content.text
                if hasattr(msg.content, "text")
                else str(msg.content)
            )
            messages.append({"role": "user", "content": content})
        elif msg.role == "assistant" and msg.content.type == "text":
            content = (
                msg.content.text
                if hasattr(msg.content, "text")
                else str(msg.content)
            )
            messages.append({"role": "assistant", "content": content})

    response = await azure_client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=max_tokens,
    )

    text = response.choices[0].message.content or ""
    return text


async def sampling_callback(
    context: RequestContext, params: CreateMessageRequestParams
):
    text = await chat(params.messages)
    return CreateMessageResult(
        role="assistant",
        model=model,
        content=TextContent(type="text", text=text),
    )


async def logging_callback(params: LoggingMessageNotificationParams):
    print(f"  [LOG] {params.data}")


async def print_progress_callback(
    progress: float, total: float | None, message: str | None
):
    if total is not None:
        percentage = (progress / total) * 100
        print(f"  [PROGRESS] {progress}/{total} ({percentage:.1f}%)")
    else:
        print(f"  [PROGRESS] {progress}")


async def run():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(
            read, write,
            sampling_callback=sampling_callback,
            logging_callback=logging_callback,
        ) as session:
            await session.initialize()

            tools = await session.list_tools()
            print("\n=== MCP Demo (Add + Summarize) ===")
            print(f"Available tools: {[t.name for t in tools.tools]}")
            print("\nCommands:")
            print("  add <a> <b>        - Add two numbers (with notifications)")
            print("  summarize <text>   - Summarize text (via Azure OpenAI)")
            print("  quit               - Exit\n")

            while True:
                try:
                    user_input = input("You> ").strip()
                except (EOFError, KeyboardInterrupt):
                    print("\nGoodbye!")
                    break

                if not user_input:
                    continue
                if user_input.lower() in ("quit", "exit", "q"):
                    print("Goodbye!")
                    break

                if user_input.lower().startswith("add "):
                    parts = user_input.split()
                    if len(parts) != 3:
                        print("Usage: add <a> <b>  (e.g. 'add 5 3')\n")
                        continue
                    try:
                        a, b = int(parts[1]), int(parts[2])
                    except ValueError:
                        print("Invalid numbers. Try again.\n")
                        continue

                    result = await session.call_tool(
                        name="add",
                        arguments={"a": a, "b": b},
                        progress_callback=print_progress_callback,
                    )
                    print(f"  Result: {a} + {b} = {result.content[0].text}\n")

                elif user_input.lower().startswith("summarize "):
                    text = user_input[len("summarize "):].strip()
                    if not text:
                        print("Usage: summarize <text>\n")
                        continue

                    print("  Summarizing...\n")
                    result = await session.call_tool(
                        name="summarize",
                        arguments={"text_to_summarize": text},
                    )
                    for block in result.content:
                        if hasattr(block, "text"):
                            print(f"  Summary: {block.text}\n")

                else:
                    print("Unknown command. Use 'add <a> <b>' or 'summarize <text>'\n")


if __name__ == "__main__":
    asyncio.run(run())
