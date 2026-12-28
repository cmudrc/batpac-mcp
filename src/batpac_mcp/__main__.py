from __future__ import annotations

import argparse
import collections.abc
import typing

from fastmcp import FastMCP

from .fastmcp_server import build_server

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
        "--sse-path",
        default="/sse",
        help="Path for the SSE transport (default: /sse).",
    )
    return parser.parse_args(argv)


def _apply_settings(
    args: argparse.Namespace,
) -> tuple[Transport, dict[str, object], FastMCP]:
    """Create and configure the FastMCP server for the requested transport.

    Returns the resolved transport, keyword arguments for ``FastMCP.run``, and
    the configured server instance ready to run.
    """
    server = build_server(
        batpac_file=args.batpac_file,
    )

    raw_transport: str = args.transport
    if raw_transport not in TRANSPORT_CHOICES:
        msg = f"Unsupported transport: {raw_transport!s}"
        raise ValueError(msg)
    transport = typing.cast(Transport, raw_transport)

    transport_kwargs: dict[str, object] = {}
    if transport != "stdio":
        transport_kwargs["host"] = args.host
        transport_kwargs["port"] = args.port
    if transport == "sse":
        transport_kwargs["path"] = args.sse_path
    elif transport == "streamable-http":
        transport_kwargs["path"] = args.streamable_http_path

    return transport, transport_kwargs, server


def main(argv: collections.abc.Sequence[str] | None = None) -> None:
    """Run the BatPaC MCP server with CLI-selected transport settings."""
    args = parse_args(argv)
    transport, transport_kwargs, server = _apply_settings(args)
    server.run(transport=transport, **transport_kwargs)


if __name__ == "__main__":
    main()
