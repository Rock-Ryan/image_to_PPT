"""Setup tool for ppt-image-to-pptx MCP Server.

Generates .mcp.json configuration for Claude Code, with automatic
path resolution so it works on any machine.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys


def _find_python_exe() -> str:
    """Find the Python executable that has ppt-image-to-pptx installed."""
    return sys.executable


def _generate_mcp_json(target_dir: str | None = None) -> dict:
    """Generate .mcp.json content with auto-resolved paths."""
    python_exe = _find_python_exe()
    return {
        "mcpServers": {
            "ppt-image-to-pptx": {
                "command": python_exe,
                "args": ["-m", "ppt_image_to_pptx.server"],
            }
        }
    }


def main():
    """CLI entry point: generate .mcp.json for Claude Code."""
    target = "."
    if len(sys.argv) > 1:
        target = sys.argv[1]

    mcp_config = _generate_mcp_json()
    mcp_path = os.path.join(target, ".mcp.json")

    # Check if .mcp.json already exists
    existing = {}
    if os.path.exists(mcp_path):
        with open(mcp_path, "r", encoding="utf-8") as f:
            existing = json.load(f)
        print(f"Found existing .mcp.json at {mcp_path}")

    # Merge with existing config
    if "mcpServers" not in existing:
        existing["mcpServers"] = {}

    existing["mcpServers"]["ppt-image-to-pptx"] = mcp_config["mcpServers"]["ppt-image-to-pptx"]

    with open(mcp_path, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)

    print(f"MCP Server configuration written to {mcp_path}")
    print(f"  Python: {_find_python_exe()}")
    print(f"  Command: {_find_python_exe()} -m ppt_image_to_pptx.server")
    print()
    print("Restart Claude Code to activate the MCP server.")
    print("Available tools: analyze_slide, image_to_pptx, batch_convert")


if __name__ == "__main__":
    main()
