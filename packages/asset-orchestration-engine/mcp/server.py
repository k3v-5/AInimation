"""Standardized MCP JSON-RPC 2.0 stdio server for Asset Orchestration Engine (AOE + UAF).

Exposes 26 verified MCP tools:
- 22 live Blender MCP socket tools (loaded from ``mcp/blender/schemas/*.json`` and forwarded
  to ``blender_mcp_addon.py`` over TCP JSON socket ``localhost:9876``): scene inspection,
  live ``bpy`` execution, Tencent Hunyuan3D, Hyper3D Rodin, PolyHaven, and Sketchfab.
- 4 native offline AOE + Universal Asset Factory (UAF) headless tools runnable without
  Blender GUI: Macro-Landscape ``.r16`` terrain generation, 2D WFC Sci-Fi level solving,
  UAF module discovery, and live Blender MCP bridge health check.

All diagnostics go strictly to ``sys.stderr``; ``sys.stdout`` carries only JSON-RPC 2.0 frames.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import socket
import sys
from typing import Dict, List, Optional, Tuple, Union

AOE_ROOT = Path(__file__).resolve().parents[1]
SCHEMAS_DIR = AOE_ROOT / "mcp" / "blender" / "schemas"
MONOREPO_ROOT = AOE_ROOT.parents[1] if (AOE_ROOT.parents[1] / "backend").exists() else AOE_ROOT

if str(AOE_ROOT) not in sys.path:
    sys.path.insert(0, str(AOE_ROOT))
if str(AOE_ROOT / "src") not in sys.path:
    sys.path.insert(1, str(AOE_ROOT / "src"))

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stderr)],
)
logger = logging.getLogger("aoe.mcp.server")

SERVER_NAME = "aoe-blender-mcp"
SERVER_VERSION = "1.1.0"
PROTOCOL_VERSION = "2024-11-05"

JSONPrimitive = Union[str, int, float, bool, None]
JSONValue = Union[JSONPrimitive, List["JSONValue"], Dict[str, "JSONValue"]]
JSONObject = Dict[str, JSONValue]


def _confine_output_path(raw_path: str) -> Path:
    """Resolve an output path and confine it inside the workspace root."""
    if not isinstance(raw_path, str) or not raw_path.strip() or "\x00" in raw_path:
        raise ValueError("Output path must be a non-empty string without null bytes.")
    base = MONOREPO_ROOT.resolve()
    candidate = Path(raw_path)
    resolved = candidate.resolve() if candidate.is_absolute() else (base / candidate).resolve()
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise ValueError(f"Path traversal rejected: '{raw_path}' escapes workspace '{base}'") from exc
    return resolved


def load_blender_tool_schemas() -> List[JSONObject]:
    """Load and normalize all 22 Blender MCP JSON tool definitions from disk."""
    tools: List[JSONObject] = []
    if not SCHEMAS_DIR.is_dir():
        return tools
    for schema_file in sorted(SCHEMAS_DIR.glob("*.json")):
        raw: JSONObject = json.loads(schema_file.read_text(encoding="utf-8"))
        name = str(raw.get("name", schema_file.stem)).strip()
        description = str(raw.get("description", "")).strip()
        params = raw.get("parameters")
        input_schema: JSONObject = (
            params if isinstance(params, dict) else {"type": "object", "properties": {}}
        )
        tools.append(
            {
                "name": name,
                "description": description,
                "inputSchema": input_schema,
            }
        )
    return tools


NATIVE_AOE_TOOLS: List[JSONObject] = [
    {
        "name": "aoe_generate_macro_landscape",
        "description": (
            "Generate a deterministic procedural macro-landscape heightfield with hydraulic and thermal "
            "erosion, Whittaker climate biomes, 5 terrain layer weightmaps (.r8), and a 16-bit binary "
            "Unreal Engine 5 Landscape heightmap (.r16) plus UE5 import script."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "name": {
                    "type": "string",
                    "default": "AOE_Terrain",
                    "description": "Sanitized identifier for the generated landscape files.",
                },
                "width": {
                    "type": "integer",
                    "default": 128,
                    "minimum": 32,
                    "maximum": 1025,
                    "description": "Heightfield width in cells (32..1025).",
                },
                "height": {
                    "type": "integer",
                    "default": 128,
                    "minimum": 32,
                    "maximum": 1025,
                    "description": "Heightfield height in cells (32..1025).",
                },
                "seed": {
                    "type": "integer",
                    "default": 42,
                    "description": "Deterministic random seed for terrain and erosion.",
                },
                "hydraulic_droplets": {
                    "type": "integer",
                    "default": 2500,
                    "minimum": 0,
                    "maximum": 100000,
                    "description": "Number of hydraulic erosion rain droplets to simulate.",
                },
                "thermal_iterations": {
                    "type": "integer",
                    "default": 6,
                    "minimum": 0,
                    "maximum": 64,
                    "description": "Number of angle-of-repose thermal erosion relaxation passes.",
                },
                "output_dir": {
                    "type": "string",
                    "default": "outputs/aoe_landscapes",
                    "description": "Workspace-confined directory where .r16, .r8, and manifest files are written.",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "aoe_generate_wfc_level",
        "description": (
            "Solve a deterministic 2D Wave Function Collapse (WFC) modular Sci-Fi interior level grid "
            "with sealed boundary walls and export an Unreal Engine 5 level manifest JSON."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "width": {
                    "type": "integer",
                    "default": 7,
                    "minimum": 3,
                    "maximum": 32,
                    "description": "Number of modular tiles along X (3..32).",
                },
                "height": {
                    "type": "integer",
                    "default": 7,
                    "minimum": 3,
                    "maximum": 32,
                    "description": "Number of modular tiles along Y (3..32).",
                },
                "seed": {
                    "type": "integer",
                    "default": 42,
                    "description": "Deterministic seed for WFC tile collapse.",
                },
                "tile_size_meters": {
                    "type": "number",
                    "default": 4.0,
                    "minimum": 1.0,
                    "maximum": 32.0,
                    "description": "Physical edge length of each modular tile in meters.",
                },
                "output_path": {
                    "type": "string",
                    "default": "outputs/aoe_levels/wfc_level.json",
                    "description": "Workspace-confined JSON path for the exported UE5 level manifest.",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "aoe_inspect_world_modules",
        "description": (
            "Inspect available Core AOE (Phases F1-F80) and Universal Asset Factory (UAF-81.0..81.92) "
            "Python packages under packages/asset-orchestration-engine/src/."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "category": {
                    "type": "string",
                    "enum": ["all", "core", "uaf"],
                    "default": "all",
                    "description": "Filter modules by 'core' (src/*), 'uaf' (src/uaf/*), or 'all'.",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "aoe_check_blender_bridge",
        "description": (
            "Probe TCP connectivity to the live Blender MCP addon socket (default localhost:9876) "
            "required by the 22 interactive Blender/Hunyuan3D/Rodin/PolyHaven/Sketchfab tools."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "host": {
                    "type": "string",
                    "default": "localhost",
                    "description": "Hostname where blender_mcp_addon.py is listening.",
                },
                "port": {
                    "type": "integer",
                    "default": 9876,
                    "minimum": 1,
                    "maximum": 65535,
                    "description": "TCP port exposed by the Blender MCP addon.",
                },
                "timeout_seconds": {
                    "type": "number",
                    "default": 1.5,
                    "minimum": 0.1,
                    "maximum": 30.0,
                    "description": "Socket connection timeout in seconds.",
                },
            },
            "additionalProperties": False,
        },
    },
]


def list_all_tools() -> List[JSONObject]:
    """Return all 26 standardized MCP tool definitions (22 Blender bridge + 4 native AOE/UAF)."""
    return [*load_blender_tool_schemas(), *NATIVE_AOE_TOOLS]


def _send_blender_socket_command(
    command_type: str,
    params: JSONObject,
    host: Optional[str] = None,
    port: Optional[int] = None,
    timeout: float = 30.0,
) -> JSONObject:
    """Forward a JSON command to the live Blender MCP TCP socket server."""
    target_host = host or os.getenv("BLENDER_MCP_HOST", "localhost")
    target_port = int(port or os.getenv("BLENDER_MCP_PORT", "9876"))
    payload = json.dumps({"type": command_type, "params": params}).encode("utf-8")

    try:
        with socket.create_connection((target_host, target_port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            sock.sendall(payload)
            chunks: List[bytes] = []
            while True:
                data = sock.recv(65536)
                if not data:
                    break
                chunks.append(data)
                try:
                    parsed: JSONObject = json.loads(b"".join(chunks).decode("utf-8"))
                    return parsed
                except json.JSONDecodeError:
                    continue
        if not chunks:
            return {"status": "error", "message": "Empty response from Blender MCP socket."}
        return json.loads(b"".join(chunks).decode("utf-8"))
    except OSError as exc:
        return {
            "status": "error",
            "bridge_offline": True,
            "host": target_host,
            "port": target_port,
            "message": (
                f"Could not connect to Blender MCP addon at {target_host}:{target_port} ({exc}). "
                "Enable packages/asset-orchestration-engine/mcp/blender/blender_mcp_addon.py in Blender "
                "and click 'Start MCP Server', or use headless AOE tools (aoe_generate_macro_landscape, "
                "aoe_generate_wfc_level)."
            ),
        }


def _handle_native_tool(name: str, args: JSONObject) -> JSONObject:
    """Execute one of the 4 offline native AOE/UAF MCP tools."""
    if name == "aoe_generate_macro_landscape":
        from src.uaf.landscape import (
            ClimateModeler,
            Heightfield2D,
            HydraulicErosionSimulator,
            MacroTerrainGenerator,
            TerrainWeightmapGenerator,
            ThermalErosionSimulator,
            UE5LandscapeExporter,
        )

        safe_name = "".join(c if (c.isalnum() or c in "_-") else "_" for c in str(args.get("name", "AOE_Terrain")))
        width = max(32, min(1025, int(args.get("width", 128))))  # type: ignore[arg-type]
        height = max(32, min(1025, int(args.get("height", 128))))  # type: ignore[arg-type]
        seed = int(args.get("seed", 42))  # type: ignore[arg-type]
        droplets = max(0, min(100000, int(args.get("hydraulic_droplets", 2500))))  # type: ignore[arg-type]
        thermal_iters = max(0, min(64, int(args.get("thermal_iterations", 6))))  # type: ignore[arg-type]
        out_dir = _confine_output_path(str(args.get("output_dir", "outputs/aoe_landscapes")))
        out_dir.mkdir(parents=True, exist_ok=True)

        hf = Heightfield2D(width=width, height=height, meters_per_cell=4.0)
        hf = MacroTerrainGenerator(seed=seed).generate(hf)
        if droplets > 0:
            hf = HydraulicErosionSimulator(seed=seed).simulate(hf, num_droplets=droplets)
        if thermal_iters > 0:
            hf = ThermalErosionSimulator().simulate(hf, iterations=thermal_iters)
        climate = ClimateModeler(seed=seed).generate_climate(hf)
        weightmaps = TerrainWeightmapGenerator.generate_weightmaps(hf, climate)

        exporter = UE5LandscapeExporter(landscape_name=safe_name)
        first_out, second_out = exporter.export_all(hf, weightmaps, out_dir)
        r16_candidates = [p for p in (first_out, second_out) if p.suffix.lower() == ".r16"]
        if not r16_candidates:
            r16_candidates = list(out_dir.glob(f"{safe_name}*.r16"))
        r16_path = r16_candidates[0] if r16_candidates else second_out

        return {
            "status": "success",
            "landscape_name": safe_name,
            "resolution": [width, height],
            "r16_path": str(r16_path),
            "r16_bytes": r16_path.stat().st_size if r16_path.exists() else 0,
            "manifest_path": str(first_out if first_out.suffix.lower() == ".json" else second_out),
            "hydraulic_droplets": droplets,
            "thermal_iterations": thermal_iters,
        }

    if name == "aoe_generate_wfc_level":
        from src.uaf.level_design import (
            UE5LevelExporter,
            WaveFunctionCollapse2D,
            create_scifi_interior_catalog_2d,
        )

        width = max(3, min(32, int(args.get("width", 7))))  # type: ignore[arg-type]
        height = max(3, min(32, int(args.get("height", 7))))  # type: ignore[arg-type]
        seed = int(args.get("seed", 42))  # type: ignore[arg-type]
        tile_size = float(args.get("tile_size_meters", 4.0))  # type: ignore[arg-type]
        out_path = _confine_output_path(str(args.get("output_path", "outputs/aoe_levels/wfc_level.json")))
        out_path.parent.mkdir(parents=True, exist_ok=True)

        catalog = create_scifi_interior_catalog_2d()
        wfc = WaveFunctionCollapse2D(width=width, height=height, tile_catalog=catalog, seed=seed, tile_size_meters=tile_size)
        wfc.constrain_boundaries()
        placed = wfc.solve()
        exporter = UE5LevelExporter()
        manifest = exporter.build_manifest(placed, {t.tile_id: t for t in catalog})
        exporter.export_to_json(manifest, out_path)

        return {
            "status": "success",
            "grid": [width, height],
            "total_tiles_solved": len(placed),
            "unique_tile_types": len({p.tile_id for p in placed.values()}),
            "output_path": str(out_path),
        }

    if name == "aoe_inspect_world_modules":
        category = str(args.get("category", "all")).lower()
        src_dir = AOE_ROOT / "src"
        uaf_dir = src_dir / "uaf"
        core_mods = sorted(
            p.name for p in src_dir.iterdir() if p.is_dir() and not p.name.startswith("__") and p.name != "uaf"
        )
        uaf_mods = sorted(
            p.name for p in uaf_dir.iterdir() if p.is_dir() and not p.name.startswith("__")
        ) if uaf_dir.is_dir() else []

        payload: JSONObject = {"status": "success", "category": category}
        if category in ("all", "core"):
            payload["core_modules_count"] = len(core_mods)
            payload["core_modules"] = core_mods  # type: ignore[assignment]
        if category in ("all", "uaf"):
            payload["uaf_modules_count"] = len(uaf_mods)
            payload["uaf_modules"] = uaf_mods  # type: ignore[assignment]
        return payload

    if name == "aoe_check_blender_bridge":
        host = str(args.get("host", os.getenv("BLENDER_MCP_HOST", "localhost")))
        port = int(args.get("port", os.getenv("BLENDER_MCP_PORT", "9876")))  # type: ignore[arg-type]
        timeout_s = float(args.get("timeout_seconds", 1.5))  # type: ignore[arg-type]
        try:
            with socket.create_connection((host, port), timeout=timeout_s):
                return {"status": "online", "host": host, "port": port}
        except OSError as exc:
            return {"status": "offline", "host": host, "port": port, "detail": str(exc)}

    raise KeyError(f"Unknown native AOE tool '{name}'")


def execute_tool(name: str, arguments: Optional[JSONObject] = None) -> Tuple[bool, JSONObject]:
    """Dispatch any of the 26 AOE MCP tools, returning ``(is_error, payload)``."""
    args: JSONObject = arguments if isinstance(arguments, dict) else {}
    native_names = {str(t["name"]) for t in NATIVE_AOE_TOOLS}
    if name in native_names:
        try:
            return False, _handle_native_tool(name, args)
        except Exception as exc:
            return True, {"status": "error", "tool": name, "error": str(exc)}

    blender_names = {str(t["name"]) for t in load_blender_tool_schemas()}
    if name in blender_names:
        res = _send_blender_socket_command(name, args)
        return bool(res.get("status") == "error"), res

    return True, {"status": "error", "error": f"Unknown tool '{name}' in {SERVER_NAME}"}


def handle_jsonrpc_message(msg: JSONObject) -> Optional[JSONObject]:
    """Process a single MCP JSON-RPC 2.0 request and return the response envelope (or None for notifications)."""
    method = str(msg.get("method", ""))
    req_id = msg.get("id")
    params_raw = msg.get("params")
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
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": list_all_tools()}}

    if method == "tools/call":
        tool_name = str(params.get("name", ""))
        tool_args_raw = params.get("arguments")
        tool_args: JSONObject = tool_args_raw if isinstance(tool_args_raw, dict) else {}
        is_error, result_payload = execute_tool(tool_name, tool_args)
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": json.dumps(result_payload, indent=2)}],
                "isError": is_error,
            },
        }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: '{method}'"},
    }


def run_stdio_server() -> int:
    """Serve MCP JSON-RPC 2.0 requests line-by-line over stdin/stdout."""
    logger.info("Starting %s v%s on stdio (%d tools)...", SERVER_NAME, SERVER_VERSION, len(list_all_tools()))
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg: JSONObject = json.loads(line)
        except json.JSONDecodeError as exc:
            err_resp = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32700, "message": f"Parse error: {exc}"},
            }
            sys.stdout.write(json.dumps(err_resp) + "\n")
            sys.stdout.flush()
            continue

        resp = handle_jsonrpc_message(msg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()
    return 0


def main() -> int:
    """CLI entrypoint supporting stdio MCP server mode and ``--list-tools`` inspection."""
    if "--list-tools" in sys.argv:
        print(json.dumps({"server": SERVER_NAME, "version": SERVER_VERSION, "tools": list_all_tools()}, indent=2))
        return 0
    return run_stdio_server()


if __name__ == "__main__":
    sys.exit(main())
