"""
Main entry point for IANIMATION Orchestrator Backend & FastMCP Protocol Server.

Supports standard MCP JSON-RPC 2.0 over stdio (for Claude Desktop / Antigravity / Cursor /
Gemini CLI) with Windows-safe stdin reading and diagnostics strictly routed to ``sys.stderr``,
plus CLI modes for schema inspection, environment health checks, and pipeline verification.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
from pathlib import Path
import sys
from typing import Dict, List, Optional, Union

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.mcp.server import FastMCPServer, mcp_server, unified_mcp_server
from backend.mcp.tools import check_environment_health

# CRITICAL MCP SPEC: Never log plain text to stdout in stdio transport mode.
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger("ianimation.main")

PROTOCOL_VERSION = "2024-11-05"
SERVER_VERSION = "1.1.0"

JSONScalar = Union[str, int, float, bool, None]
JSONValue = Union[JSONScalar, List["JSONValue"], Dict[str, "JSONValue"]]
JSONObject = Dict[str, JSONValue]


def handle_mcp_payload(payload: JSONObject, server: FastMCPServer) -> Optional[JSONObject]:
    """Handle one MCP JSON-RPC 2.0 request (or legacy direct ``{"tool": ...}`` payload)."""
    # 1. Standard MCP JSON-RPC 2.0 framing
    if "jsonrpc" in payload or "method" in payload:
        method = str(payload.get("method", ""))
        req_id = payload.get("id")
        params_raw = payload.get("params")
        params: JSONObject = params_raw if isinstance(params_raw, dict) else {}

        if method == "notifications/initialized" or (req_id is None and method.startswith("notifications/")):
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": PROTOCOL_VERSION,
                    "capabilities": {"tools": {"listChanged": False}},
                    "serverInfo": {"name": server.server_name, "version": SERVER_VERSION},
                },
            }

        if method == "ping":
            return {"jsonrpc": "2.0", "id": req_id, "result": {}}

        if method == "tools/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"tools": server.get_all_tool_schemas()},  # type: ignore[dict-item]
            }

        if method == "tools/call":
            tool_name = str(params.get("name", ""))
            args_raw = params.get("arguments")
            tool_args = args_raw if isinstance(args_raw, dict) else {}
            try:
                result = server.call_tool(tool_name, **tool_args)  # type: ignore[arg-type]
                serialized = result.model_dump(mode="json") if hasattr(result, "model_dump") else result
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [{"type": "text", "text": json.dumps(serialized, indent=2)}],
                        "isError": False,
                    },
                }
            except Exception as exc:
                logger.error("MCP tool '%s' error: %s", tool_name, exc)
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {
                        "content": [
                            {
                                "type": "text",
                                "text": json.dumps(
                                    {"status": "error", "tool": tool_name, "error": str(exc)},
                                    indent=2,
                                ),
                            }
                        ],
                        "isError": True,
                    },
                }

        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: '{method}'"},
        }

    # 2. Legacy direct tool invocation envelope (retrocompatibility)
    tool_name = str(payload.get("tool", ""))
    args_raw = payload.get("arguments")
    tool_args = args_raw if isinstance(args_raw, dict) else {}
    call_id = payload.get("id", "call_0")

    if tool_name in server.tools:
        try:
            result = server.call_tool(tool_name, **tool_args)  # type: ignore[arg-type]
            serialized = result.model_dump(mode="json") if hasattr(result, "model_dump") else result
            return {"id": call_id, "status": "success", "result": serialized}  # type: ignore[dict-item]
        except Exception as exc:
            return {"id": call_id, "status": "error", "error": str(exc)}

    return {
        "id": call_id,
        "status": "error",
        "error": f"Tool '{tool_name}' not found. Available: {server.list_tools()}",
    }


async def run_stdio_mcp(server: FastMCPServer) -> None:
    """
    Run the FastMCP server over stdin/stdout conforming to MCP JSON-RPC 2.0.
    Uses ``asyncio.to_thread(sys.stdin.readline)`` for full Windows/POSIX compatibility.
    """
    logger.info(
        "Starting %s v%s in MCP stdio mode (%d tools)...",
        server.server_name,
        SERVER_VERSION,
        len(server.list_tools()),
    )

    while True:
        raw_line = await asyncio.to_thread(sys.stdin.readline)
        if not raw_line:
            break
        line = raw_line.strip()
        if not line:
            continue
        try:
            payload: JSONObject = json.loads(line)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err_resp) + "\n")
            sys.stdout.flush()
            continue

        response = handle_mcp_payload(payload, server)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


def run_pipeline_verification() -> int:
    """Execute the automated end-to-end verification pipeline."""
    logger.info("Executing End-to-End Orchestrator Pipeline Verification...")
    from scripts.verify_pipeline import main as run_verify_main

    return run_verify_main()


def main() -> int:
    """CLI entry point parsing modes: stdio, list-tools, schemas, health, or verify."""
    parser = argparse.ArgumentParser(description="IANIMATION 3D AI Orchestrator & Unified MCP Gateway")
    parser.add_argument(
        "--mode",
        choices=["stdio", "verify", "list-tools", "schemas", "health"],
        default="stdio",
        help="Execution mode (stdio for MCP JSON-RPC 2.0, schemas for JSON Schema dump, health for runtime diagnostics).",
    )
    parser.add_argument(
        "--legacy-6",
        action="store_true",
        help="Expose only the minimal 6-tool core server instead of the 12-tool unified gateway.",
    )
    args = parser.parse_args()
    active_server = mcp_server if args.legacy_6 else unified_mcp_server

    if args.mode == "list-tools":
        print(
            json.dumps(
                {
                    "server": active_server.server_name,
                    "version": SERVER_VERSION,
                    "tools": active_server.list_tools(),
                },
                indent=2,
            )
        )
        return 0
    if args.mode == "schemas":
        print(
            json.dumps(
                {
                    "server": active_server.server_name,
                    "version": SERVER_VERSION,
                    "tools": active_server.get_all_tool_schemas(),
                },
                indent=2,
            )
        )
        return 0
    if args.mode == "health":
        report = check_environment_health()
        print(report.model_dump_json(indent=2))
        return 0 if report.monorepo_valid else 1
    if args.mode == "verify":
        return run_pipeline_verification()

    try:
        asyncio.run(run_stdio_mcp(active_server))
        return 0
    except KeyboardInterrupt:
        logger.info("FastMCP Server terminated by user.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
