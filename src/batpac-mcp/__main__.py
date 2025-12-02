from __future__ import annotations

import argparse
import collections.abc
import typing

import mcp.server.fastmcp

from fastmcp_server import build_server

Transport = typing.Literal["stdio", "sse", "streamable-http"]

TRANSPORT_CHOICES: tuple[Transport, ...] = (
    "stdio",
    "sse",
    "streamable-http",
)


def parse_args(argv: collections.abc.Sequence[str] | None = None) -> argparse.Namespace:
    """Parse command-line arguments for the MCP server runner."""
    parser = argparse.ArgumentParser(description="Run the BatPaC MCP server.")
    parser.add_argument(
        "--batpac_file",
        help="Path to BatPaC file.",
    )
    parser.add_argument(
        "--transport",
        choices=list(TRANSPORT_CHOICES),
        default="stdio",
        help="Transport to expose (default: stdio).",
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Host interface to bind for HTTP transports (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Port to bind for HTTP transports (default: 8000).",
    )
    parser.add_argument(
        "--streamable-http-path",
        default="/mcp",
        help="Path for the streamable HTTP transport (default: /mcp).",
    )
    parser.add_argument(
        "--mount-path",
        default="/",
        help="Starlette mount path for SSE transport (default: /).",
    )
    parser.add_argument(
        "--sse-path",
        default="/sse",
        help="Path for the SSE transport (default: /sse).",
    )
    parser.add_argument(
        "--message-path",
        default="/messages/",
        help="Path for the message transport (default: /messages/).",
    )
    return parser.parse_args(argv)


def _apply_settings(
    args: argparse.Namespace,
) -> tuple[Transport, str | None, mcp.server.fastmcp.FastMCP]:
    """Create and configure the FastMCP server for the requested transport.

    Returns a tuple of the resolved transport identifier, the mount path (when
    applicable), and the configured server instance ready to run.
    """
    server = build_server(
        batpac_file=args.batpac_file,
    )
    server.settings.host = args.host
    server.settings.port = args.port
    server.settings.mount_path = args.mount_path
    server.settings.sse_path = args.sse_path
    server.settings.message_path = args.message_path

    raw_transport: str = args.transport
    if raw_transport not in TRANSPORT_CHOICES:
        msg = f"Unsupported transport: {raw_transport!s}"
        raise ValueError(msg)
    transport = typing.cast(Transport, raw_transport)

    mount_path = args.mount_path if transport == "sse" else None

    if transport == "streamable-http":
        server.settings.streamable_http_path = args.streamable_http_path

    return transport, mount_path, server


def main(argv: collections.abc.Sequence[str] | None = None) -> None:
    """Run the BatPaC MCP server with CLI-selected transport settings."""
    args = parse_args(argv)
    args.batpac_file = "BatPaC 5.0 2022-02-09.xlsm"
    transport, mount_path, server = _apply_settings(args)
    server.run(transport=transport, mount_path=mount_path)


if __name__ == "__main__":
    main()
