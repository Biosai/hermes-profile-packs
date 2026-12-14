#!/usr/bin/env python3
"""Expose the profile's public legal lookups over local MCP stdio."""

from mcp.server.fastmcp import FastMCP
from mcp.types import ToolAnnotations

from legal_sources import get_eu_article, get_flemish_article, search_flemish


server = FastMCP(
    "Official Legal Sources",
    instructions="Search and retrieve public legislation. Send only public citations and general search terms.",
)
read_only = ToolAnnotations(readOnlyHint=True, openWorldHint=True)
for lookup in (search_flemish, get_flemish_article, get_eu_article):
    server.add_tool(lookup, annotations=read_only, structured_output=True)


if __name__ == "__main__":
    server.run(transport="stdio")
