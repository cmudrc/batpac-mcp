# An MCP for BatPaC

---

This repo provides a Model Context Protocol (MCP) server and command-line runner for BatPaC. More specifically, this project provides:
- A thin MCP server that exposes BatPaC evaluation routines (MIMO and Python helpers) over standard MCP transports (stdio, SSE, streamable HTTP).
- Utilities to drive the BatPaC Excel workbook via xlwings and return numeric outputs programmatically.

## Installation

1. Install from source (editable):
```shell
python -m pip install -e .
```

2. Or install normally:
```shell
python -m pip install .
```

## CLI usage

Run the MCP server which exposes the tools. By default the server uses stdio transport; other transports are available.

- Run with stdio (default):
```shell
python -m batpac_mcp --transport stdio --batpac_file /path/to/BatPaC.xlsm
```

- Run with streamable HTTP:
```shell
python -m batpac_mcp --transport streamable-http --port 8000 --streamable-http-path /mcp --batpac_file /path/to/BatPaC.xlsm
```

- Run with SSE:
```shell
python -m batpac_mcp --transport sse --mount-path / --sse-path /sse --batpac_file /path/to/BatPaC.xlsm
```

## Programmatic usage (library)

The package exposes `build_server` which creates a configured `mcp.server.fastmcp.FastMCP` instance with the BatPaC tools registered.

```python
from batpac_mcp import build_server

server = build_server(batpac_file="/path/to/BatPaC.xlsm")
server.run(transport="stdio")
```

## Integration
After installation you can use this in MCP clients with a format like this:
```json
{
  "command": "batpac-mcp-server",
  "args": [
    "--transport",
    "stdio",
    "--batpac_file",
    "path/to/your/version/of/BatPaC 5.0 2022-02-09.xlsm"
  ]
}
```
