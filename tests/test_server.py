import os
import sys
from pathlib import Path

import pytest
from fastmcp import Client
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from batpac_mcp.__main__ import _apply_settings, parse_args
from batpac_mcp.fastmcp_server import build_server


@pytest.mark.anyio()
async def test_fastmcp_server_exposes_batpac_tool():
    """The organization-standard FastMCP runtime registers the BatPaC tool."""
    server = build_server(batpac_file=None)

    async with Client(server) as client:
        tools = await client.list_tools()

    assert {tool.name for tool in tools} == {"run_batpac_mimo"}


def test_streamable_http_cli_uses_fastmcp_run_arguments():
    """HTTP settings are forwarded through the external FastMCP run API."""
    args = parse_args(
        [
            "--transport",
            "streamable-http",
            "--host",
            "127.0.0.2",
            "--port",
            "8100",
            "--streamable-http-path",
            "/custom-mcp",
        ]
    )

    transport, transport_kwargs, _server = _apply_settings(args)

    assert transport == "streamable-http"
    assert transport_kwargs == {
        "host": "127.0.0.2",
        "port": 8100,
        "path": "/custom-mcp",
    }


@pytest.mark.asyncio
async def test_stdio_server_exposes_batpac_tool():
    """The packaged CLI completes an MCP handshake over stdio."""
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "batpac_mcp",
            "--transport",
            "stdio",
            "--batpac_file",
            "unused-in-discovery.xlsm",
        ],
    )

    async with (
        stdio_client(server_params) as (read, write),
        ClientSession(read, write) as session,
    ):
        await session.initialize()
        tools_result = await session.list_tools()

    assert {tool.name for tool in tools_result.tools} == {"run_batpac_mimo"}


@pytest.mark.asyncio
async def test_run_batpac_mimo_tool():
    """Spin up the MCP server over stdio and call the BatPaC tool once."""

    workbook = os.environ.get("BATPAC_TEST_WORKBOOK")
    if workbook is None or not Path(workbook).is_file():
        pytest.skip("set BATPAC_TEST_WORKBOOK to run the Excel integration test")

    # Define server parameters
    server_params = StdioServerParameters(
        command=sys.executable,
        args=[
            "-m",
            "batpac_mcp",
            "--transport",
            "stdio",
            "--batpac_file",
            workbook,
        ],
    )

    async with (
        stdio_client(server_params) as (read, write),
        ClientSession(read, write) as session,
    ):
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
        if result.structured_content is not None:
            assert isinstance(result.structured_content, dict)
            assert result.structured_content  # not empty
        else:
            # For plain text / JSON-string results:
            assert result.content
