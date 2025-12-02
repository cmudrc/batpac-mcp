import sys

import pytest
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


@pytest.mark.asyncio
async def test_run_batpac_mimo_tool():
    """Spin up the MCP server over stdio and call the BatPaC tool once."""

    # Define server parameters
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "batpac_mcp",
            "--transport",
            "stdio",
            "--batpac_file",
            "/Users/work/PycharmProjects/batpac-mcp/BatPaC 5.0 2022-02-09.xlsm",
        ],
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Handshake
            await session.initialize()

            # 1) Make sure the tool is actually exposed
            tools_result = await session.list_tools()
            tool_names = [t.name for t in tools_result.tools]
            assert "run_batpac_mimo" in tool_names

            # 2) Call the tool once with a simple example input
            result = await session.call_tool(
                "run_batpac_mimo",
                arguments={
                    "x_t_um": 120.0,
                    "x_s": 240,
                    "x_cp": 2,
                    "x_mpr": 10,
                    "x_r": 2,
                    "x_bmax_um": 140.0,
                    "visible": False,
                },
            )

            print(result)

            # Very light-touch assertions: the call completed and produced *some* payload
            # CallToolResult shape depends on how your tool returns; both are fine.
            assert result is not None
            # For structured output tools:
            if getattr(result, "structuredContent", None) is not None:
                assert isinstance(result.structuredContent, dict)
                assert result.structuredContent  # not empty
            else:
                # For plain text / JSON-string results:
                assert result.content
