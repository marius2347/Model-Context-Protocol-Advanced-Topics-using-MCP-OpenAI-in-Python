from mcp.server.fastmcp import FastMCP, Context
from mcp.types import SamplingMessage, TextContent
import asyncio

mcp = FastMCP(name="Demo Server")


@mcp.tool()
async def add(a: int, b: int, ctx: Context) -> int:
    """Add two numbers together (with progress notifications)."""
    await ctx.debug(f"Received inputs: a={a}, b={b}")
    await ctx.info("Preparing to add...")
    await ctx.report_progress(0, 100)

    await asyncio.sleep(1)

    await ctx.info("Validating inputs...")
    await ctx.report_progress(25, 100)

    if a < 0 or b < 0:
        await ctx.warning(f"Negative number detected: a={a}, b={b}")

    await asyncio.sleep(1)

    await ctx.info("Performing addition...")
    await ctx.report_progress(50, 100)

    result = a + b

    await asyncio.sleep(1)

    await ctx.info(f"Computation complete: {a} + {b} = {result}")
    await ctx.report_progress(75, 100)

    if result > 1000:
        await ctx.warning("Result is very large!")

    await ctx.debug(f"Returning result: {result}")
    await ctx.report_progress(100, 100)

    return result


@mcp.tool()
async def summarize(text_to_summarize: str, ctx: Context):
    """Summarize text using the LLM (via sampling)."""
    prompt = f"""Please summarize the following text:\n{text_to_summarize}"""

    result = await ctx.session.create_message(
        messages=[
            SamplingMessage(
                role="user", content=TextContent(type="text", text=prompt)
            )
        ],
        max_tokens=4000,
        system_prompt="You are a helpful research assistant.",
    )

    if result.content.type == "text":
        return result.content.text
    else:
        raise ValueError("Sampling failed")


if __name__ == "__main__":
    mcp.run(transport="stdio")
