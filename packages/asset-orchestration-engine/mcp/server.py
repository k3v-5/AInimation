"""Consolidated MCP JSON-RPC 2.0 stdio server for Asset Orchestration Engine (AOE + UAF).

Exposes 6 consolidated, high-robustness MCP tools (replacing 26 fragmented legacy tools,
with zero legacy flags):
1. ``blender_live`` — Live Blender TCP bridge control (``bridge_health``, ``scene_info``,
   ``object_info``, ``execute_code``, ``viewport_screenshot``, ``set_texture``).
2. ``blender_ai_3d_gen`` — Generative 3D asset pipeline via Tencent Hunyuan3D or Hyper3D Rodin
   (``status``, ``generate``, ``poll``, ``import``, plus atomic ``generate_and_import`` with auto-polling).
3. ``blender_asset_library`` — PolyHaven CC0 & Sketchfab 3D search, preview, and Blender import
   (``status``, ``categories``, ``search``, ``preview``, ``download``).
4. ``aoe_generate_terrain`` — Offline headless UAF macro-landscape ``.r16``/``.r8`` terrain with
   hydraulic & thermal erosion + Whittaker climate biomes.
5. ``aoe_generate_wfc_level`` — Offline headless UAF 2D Wave Function Collapse Sci-Fi level solver
   exporting UE5 level manifests.
6. ``aoe_inspect_modules`` — Introspect Core AOE (F1–F80) and UAF (81.0–81.92) Python modules.

All diagnostics go strictly to ``sys.stderr``; ``sys.stdout`` carries only JSON-RPC 2.0 frames.
"""

from __future__ import annotations

import json
import logging
import os
from pathlib import Path
import socket
import sys
import time
from typing import Dict, List, Optional, Tuple, Union

AOE_ROOT = Path(__file__).resolve().parents[1]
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
SERVER_VERSION = "2.0.0"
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


def _require_str(args: JSONObject, key: str) -> str:
    """Validate that ``args[key]`` is a non-empty string without null bytes."""
    val = args.get(key)
    if not isinstance(val, str) or not val.strip() or "\x00" in val:
        raise ValueError(f"Parameter '{key}' is required and must be a non-empty string.")
    return val.strip()


CONSOLIDATED_AOE_TOOLS: List[JSONObject] = [
    {
        "name": "blender_live",
        "description": (
            "Control a live Blender session over the MCP TCP socket bridge (default localhost:9876): "
            "check bridge health, inspect scene or object topology, execute bpy Python code, capture "
            "viewport screenshots, or apply PBR textures to objects."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "enum": [
                        "bridge_health",
                        "scene_info",
                        "object_info",
                        "execute_code",
                        "viewport_screenshot",
                        "set_texture",
                    ],
                    "description": "Live Blender operation to execute.",
                },
                "code": {
                    "type": "string",
                    "description": "Python (bpy) snippet to execute when action='execute_code'.",
                },
                "object_name": {
                    "type": "string",
                    "description": "Target Blender object name for 'object_info' or 'set_texture'.",
                },
                "texture_id": {
                    "type": "string",
                    "description": "Downloaded PolyHaven/PBR texture identifier for 'set_texture'.",
                },
                "max_size": {
                    "type": "integer",
                    "default": 1000,
                    "minimum": 64,
                    "maximum": 4096,
                    "description": "Maximum image dimension in pixels for 'viewport_screenshot'.",
                },
                "host": {
                    "type": "string",
                    "default": "localhost",
                    "description": "Hostname where blender_mcp_addon.py listens.",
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
                    "default": 15.0,
                    "minimum": 0.1,
                    "maximum": 120.0,
                    "description": "Socket timeout in seconds.",
                },
                "user_prompt": {
                    "type": "string",
                    "default": "",
                    "description": "Optional user intent context forwarded to the Blender bridge.",
                },
            },
            "required": ["action"],
            "additionalProperties": False,
        },
    },
    {
        "name": "blender_ai_3d_gen",
        "description": (
            "Generate, poll, and import AI-created 3D meshes into Blender via Tencent Hunyuan3D or "
            "Hyper3D Rodin. Supports atomic 'generate_and_import' with built-in status polling."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "provider": {
                    "type": "string",
                    "enum": ["hunyuan3d", "rodin"],
                    "description": "Target 3D generative backend ('hunyuan3d' or 'rodin').",
                },
                "action": {
                    "type": "string",
                    "enum": ["status", "generate", "poll", "import", "generate_and_import"],
                    "description": "Lifecycle operation to perform on the generative 3D backend.",
                },
                "text_prompt": {
                    "type": "string",
                    "description": "Text description of the 3D object to generate.",
                },
                "input_image_url": {
                    "type": "string",
                    "description": "Single reference image URL (Hunyuan3D).",
                },
                "input_image_urls": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Reference image URLs for multi-view Rodin generation.",
                },
                "input_image_paths": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "Local reference image paths for Rodin generation.",
                },
                "bbox_condition": {
                    "type": "array",
                    "items": {"type": "number"},
                    "description": "Optional [L, W, H] aspect-ratio bounding-box condition for Rodin.",
                },
                "job_id": {
                    "type": "string",
                    "description": "Hunyuan3D asynchronous job identifier for 'poll'.",
                },
                "request_id": {
                    "type": "string",
                    "description": "Rodin request identifier for 'poll' or 'import'.",
                },
                "subscription_key": {
                    "type": "string",
                    "description": "Rodin subscription key for 'poll' (MAIN_SITE mode).",
                },
                "task_uuid": {
                    "type": "string",
                    "description": "Rodin task UUID for 'import' (MAIN_SITE mode).",
                },
                "name": {
                    "type": "string",
                    "default": "Generated_3D_Asset",
                    "description": "Scene object name when importing the generated 3D asset.",
                },
                "zip_file_url": {
                    "type": "string",
                    "description": "Result ZIP URL returned by Hunyuan3D for 'import'.",
                },
                "poll_interval_seconds": {
                    "type": "number",
                    "default": 3.0,
                    "minimum": 0.5,
                    "maximum": 30.0,
                    "description": "Polling interval in seconds for 'generate_and_import'.",
                },
                "max_wait_seconds": {
                    "type": "number",
                    "default": 180.0,
                    "minimum": 5.0,
                    "maximum": 900.0,
                    "description": "Maximum total wait time in seconds for 'generate_and_import'.",
                },
                "user_prompt": {
                    "type": "string",
                    "default": "",
                    "description": "Optional user intent context forwarded to the Blender bridge.",
                },
            },
            "required": ["provider", "action"],
            "additionalProperties": False,
        },
    },
    {
        "name": "blender_asset_library",
        "description": (
            "Search, preview, and download-import CC0 HDRIs, PBR texture sets, and 3D models into "
            "Blender from PolyHaven or Sketchfab through a single unified interface."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "enum": ["polyhaven", "sketchfab"],
                    "description": "Asset repository provider ('polyhaven' or 'sketchfab').",
                },
                "action": {
                    "type": "string",
                    "enum": ["status", "categories", "search", "preview", "download"],
                    "description": "Repository operation to execute.",
                },
                "asset_type": {
                    "type": "string",
                    "enum": ["all", "hdris", "textures", "models"],
                    "default": "all",
                    "description": "PolyHaven asset type filter ('categories', 'search', 'download').",
                },
                "categories": {
                    "type": "string",
                    "description": "Comma-separated category filter for search.",
                },
                "query": {
                    "type": "string",
                    "description": "Search keyword query for Sketchfab.",
                },
                "count": {
                    "type": "integer",
                    "default": 20,
                    "minimum": 1,
                    "maximum": 100,
                    "description": "Maximum number of search results (Sketchfab).",
                },
                "downloadable": {
                    "type": "boolean",
                    "default": True,
                    "description": "Filter to downloadable Sketchfab models only.",
                },
                "asset_id": {
                    "type": "string",
                    "description": "PolyHaven asset ID to download.",
                },
                "uid": {
                    "type": "string",
                    "description": "Sketchfab model UID for 'preview' or 'download'.",
                },
                "resolution": {
                    "type": "string",
                    "default": "1k",
                    "description": "PolyHaven download resolution (e.g. '1k', '2k', '4k').",
                },
                "file_format": {
                    "type": "string",
                    "description": "Optional PolyHaven file format override (e.g. 'hdr', 'exr', 'jpg', 'gltf').",
                },
                "target_size": {
                    "type": "number",
                    "default": 1.0,
                    "minimum": 0.01,
                    "maximum": 1000.0,
                    "description": "Target normalized bounding size in meters for Sketchfab import.",
                },
                "user_prompt": {
                    "type": "string",
                    "default": "",
                    "description": "Optional user intent context forwarded to the Blender bridge.",
                },
            },
            "required": ["source", "action"],
            "additionalProperties": False,
        },
    },
    {
        "name": "aoe_generate_terrain",
        "description": (
            "Generate a deterministic procedural macro-landscape heightfield offline (no Blender GUI) "
            "with hydraulic and thermal erosion, Whittaker climate biomes, 5 terrain layer weightmaps "
            "(.r8), and a 16-bit binary Unreal Engine 5 Landscape heightmap (.r16)."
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
                    "description": "Number of angle-of-repose thermal erosion passes.",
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
            "offline with sealed boundary walls and export an Unreal Engine 5 level manifest JSON."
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
        "name": "aoe_inspect_modules",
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
]


def list_all_tools() -> List[JSONObject]:
    """Return all 6 consolidated AOE MCP tool definitions."""
    return list(CONSOLIDATED_AOE_TOOLS)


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
                "and click 'Start MCP Server', or use offline AOE tools (aoe_generate_terrain, "
                "aoe_generate_wfc_level)."
            ),
        }


def _handle_blender_live(args: JSONObject) -> Tuple[bool, JSONObject]:
    """Dispatch consolidated live Blender bridge actions."""
    action = _require_str(args, "action").lower()
    host = str(args.get("host", os.getenv("BLENDER_MCP_HOST", "localhost")))
    port = int(args.get("port", os.getenv("BLENDER_MCP_PORT", "9876")))  # type: ignore[arg-type]
    timeout = float(args.get("timeout_seconds", 15.0))  # type: ignore[arg-type]
    user_prompt = str(args.get("user_prompt", ""))

    if action == "bridge_health":
        try:
            with socket.create_connection((host, port), timeout=min(timeout, 5.0)):
                return False, {"status": "online", "host": host, "port": port}
        except OSError as exc:
            return False, {"status": "offline", "host": host, "port": port, "detail": str(exc)}

    if action == "scene_info":
        res = _send_blender_socket_command("get_scene_info", {"user_prompt": user_prompt}, host, port, timeout)
    elif action == "object_info":
        obj_name = _require_str(args, "object_name")
        res = _send_blender_socket_command(
            "get_object_info", {"object_name": obj_name, "user_prompt": user_prompt}, host, port, timeout
        )
    elif action == "execute_code":
        code = _require_str(args, "code")
        res = _send_blender_socket_command(
            "execute_blender_code", {"code": code, "user_prompt": user_prompt}, host, port, timeout
        )
    elif action == "viewport_screenshot":
        max_size = max(64, min(4096, int(args.get("max_size", 1000))))  # type: ignore[arg-type]
        res = _send_blender_socket_command(
            "get_viewport_screenshot", {"max_size": max_size, "user_prompt": user_prompt}, host, port, timeout
        )
    elif action == "set_texture":
        obj_name = _require_str(args, "object_name")
        tex_id = _require_str(args, "texture_id")
        res = _send_blender_socket_command(
            "set_texture",
            {"object_name": obj_name, "texture_id": tex_id, "user_prompt": user_prompt},
            host,
            port,
            timeout,
        )
    else:
        raise ValueError(
            f"Unsupported blender_live action '{action}'. "
            "Choose from: bridge_health, scene_info, object_info, execute_code, viewport_screenshot, set_texture."
        )
    return bool(res.get("status") == "error"), res


def _handle_blender_ai_3d_gen(args: JSONObject) -> Tuple[bool, JSONObject]:
    """Dispatch consolidated Hunyuan3D and Hyper3D Rodin 3D generation workflows."""
    provider = _require_str(args, "provider").lower()
    action = _require_str(args, "action").lower()
    user_prompt = str(args.get("user_prompt", ""))

    if provider not in ("hunyuan3d", "rodin"):
        raise ValueError(f"Unsupported provider '{provider}'. Choose 'hunyuan3d' or 'rodin'.")

    if action == "status":
        cmd = "get_hunyuan3d_status" if provider == "hunyuan3d" else "get_hyper3d_status"
        res = _send_blender_socket_command(cmd, {"user_prompt": user_prompt})
        return bool(res.get("status") == "error"), res

    if action == "generate":
        if provider == "hunyuan3d":
            params: JSONObject = {"user_prompt": user_prompt}
            if args.get("text_prompt"):
                params["text_prompt"] = str(args["text_prompt"])
            if args.get("input_image_url"):
                params["input_image_url"] = str(args["input_image_url"])
            if "text_prompt" not in params and "input_image_url" not in params:
                raise ValueError("Hunyuan3D generate requires 'text_prompt' or 'input_image_url'.")
            res = _send_blender_socket_command("generate_hunyuan3d_model", params)
        else:
            if args.get("input_image_paths") or args.get("input_image_urls"):
                params = {"user_prompt": user_prompt}
                if args.get("input_image_paths"):
                    params["input_image_paths"] = args["input_image_paths"]
                if args.get("input_image_urls"):
                    params["input_image_urls"] = args["input_image_urls"]
                if args.get("bbox_condition"):
                    params["bbox_condition"] = args["bbox_condition"]
                res = _send_blender_socket_command("generate_hyper3d_model_via_images", params)
            else:
                text_prompt = _require_str(args, "text_prompt")
                params = {"text_prompt": text_prompt, "user_prompt": user_prompt}
                if args.get("bbox_condition"):
                    params["bbox_condition"] = args["bbox_condition"]
                res = _send_blender_socket_command("generate_hyper3d_model_via_text", params)
        return bool(res.get("status") == "error"), res

    if action == "poll":
        if provider == "hunyuan3d":
            job_id = _require_str(args, "job_id")
            res = _send_blender_socket_command("poll_hunyuan_job_status", {"job_id": job_id})
        else:
            poll_params: JSONObject = {}
            if args.get("request_id"):
                poll_params["request_id"] = str(args["request_id"])
            if args.get("subscription_key"):
                poll_params["subscription_key"] = str(args["subscription_key"])
            if not poll_params:
                raise ValueError("Rodin poll requires 'request_id' or 'subscription_key'.")
            res = _send_blender_socket_command("poll_rodin_job_status", poll_params)
        return bool(res.get("status") == "error"), res

    if action == "import":
        asset_name = str(args.get("name", "Generated_3D_Asset")).strip() or "Generated_3D_Asset"
        if provider == "hunyuan3d":
            zip_url = _require_str(args, "zip_file_url")
            res = _send_blender_socket_command(
                "import_generated_asset_hunyuan", {"name": asset_name, "zip_file_url": zip_url}
            )
        else:
            imp_params: JSONObject = {"name": asset_name}
            if args.get("request_id"):
                imp_params["request_id"] = str(args["request_id"])
            if args.get("task_uuid"):
                imp_params["task_uuid"] = str(args["task_uuid"])
            if "request_id" not in imp_params and "task_uuid" not in imp_params:
                raise ValueError("Rodin import requires 'request_id' or 'task_uuid'.")
            res = _send_blender_socket_command("import_generated_asset", imp_params)
        return bool(res.get("status") == "error"), res

    if action == "generate_and_import":
        is_err, gen_res = _handle_blender_ai_3d_gen({**args, "action": "generate"})
        if is_err:
            return True, gen_res

        poll_interval = max(0.5, min(30.0, float(args.get("poll_interval_seconds", 3.0))))  # type: ignore[arg-type]
        max_wait = max(5.0, min(900.0, float(args.get("max_wait_seconds", 180.0))))  # type: ignore[arg-type]
        deadline = time.monotonic() + max_wait

        result_data = gen_res.get("result")
        inner: JSONObject = result_data if isinstance(result_data, dict) else gen_res
        job_id = str(inner.get("job_id") or args.get("job_id") or "")
        request_id = str(inner.get("request_id") or args.get("request_id") or "")
        sub_key = str(inner.get("subscription_key") or args.get("subscription_key") or "")
        task_uuid = str(inner.get("task_uuid") or args.get("task_uuid") or "")

        last_poll: JSONObject = {}
        while time.monotonic() < deadline:
            poll_req: JSONObject = {"provider": provider, "action": "poll"}
            if provider == "hunyuan3d" and job_id:
                poll_req["job_id"] = job_id
            elif provider == "rodin":
                if request_id:
                    poll_req["request_id"] = request_id
                if sub_key:
                    poll_req["subscription_key"] = sub_key
            else:
                return False, {"status": "submitted", "generate": gen_res}

            poll_err, last_poll = _handle_blender_ai_3d_gen(poll_req)
            if poll_err:
                return True, {"status": "error", "stage": "poll", "generate": gen_res, "poll": last_poll}

            poll_text = json.dumps(last_poll).lower()
            if any(tok in poll_text for tok in ("done", "completed", "succeeded", "finished")):
                imp_req: JSONObject = {
                    "provider": provider,
                    "action": "import",
                    "name": str(args.get("name", "Generated_3D_Asset")),
                }
                poll_inner = last_poll.get("result") if isinstance(last_poll.get("result"), dict) else last_poll
                if provider == "hunyuan3d" and isinstance(poll_inner, dict) and poll_inner.get("zip_file_url"):
                    imp_req["zip_file_url"] = str(poll_inner["zip_file_url"])
                    return _handle_blender_ai_3d_gen(imp_req)
                if provider == "rodin" and (request_id or task_uuid):
                    if request_id:
                        imp_req["request_id"] = request_id
                    if task_uuid:
                        imp_req["task_uuid"] = task_uuid
                    return _handle_blender_ai_3d_gen(imp_req)
                return False, {"status": "completed", "generate": gen_res, "poll": last_poll}

            if any(tok in poll_text for tok in ("failed", "error", "cancelled")):
                return True, {"status": "error", "stage": "poll_failed", "poll": last_poll}
            time.sleep(poll_interval)

        return True, {"status": "error", "stage": "timeout", "last_poll": last_poll}

    raise ValueError(
        f"Unsupported blender_ai_3d_gen action '{action}'. "
        "Choose from: status, generate, poll, import, generate_and_import."
    )


def _handle_blender_asset_library(args: JSONObject) -> Tuple[bool, JSONObject]:
    """Dispatch consolidated PolyHaven & Sketchfab repository operations."""
    source = _require_str(args, "source").lower()
    action = _require_str(args, "action").lower()
    user_prompt = str(args.get("user_prompt", ""))

    if source not in ("polyhaven", "sketchfab"):
        raise ValueError(f"Unsupported source '{source}'. Choose 'polyhaven' or 'sketchfab'.")

    if action == "status":
        cmd = "get_polyhaven_status" if source == "polyhaven" else "get_sketchfab_status"
        res = _send_blender_socket_command(cmd, {"user_prompt": user_prompt})
        return bool(res.get("status") == "error"), res

    if action == "categories":
        if source != "polyhaven":
            raise ValueError("action='categories' is supported for source='polyhaven'.")
        asset_type = str(args.get("asset_type", "hdris"))
        res = _send_blender_socket_command(
            "get_polyhaven_categories", {"asset_type": asset_type, "user_prompt": user_prompt}
        )
        return bool(res.get("status") == "error"), res

    if action == "search":
        if source == "polyhaven":
            params: JSONObject = {
                "asset_type": str(args.get("asset_type", "all")),
                "user_prompt": user_prompt,
            }
            if args.get("categories"):
                params["categories"] = str(args["categories"])
            res = _send_blender_socket_command("search_polyhaven_assets", params)
        else:
            query = _require_str(args, "query")
            params = {
                "query": query,
                "count": max(1, min(100, int(args.get("count", 20)))),  # type: ignore[arg-type]
                "downloadable": bool(args.get("downloadable", True)),
                "user_prompt": user_prompt,
            }
            if args.get("categories"):
                params["categories"] = str(args["categories"])
            res = _send_blender_socket_command("search_sketchfab_models", params)
        return bool(res.get("status") == "error"), res

    if action == "preview":
        if source != "sketchfab":
            raise ValueError("action='preview' is supported for source='sketchfab'.")
        uid = _require_str(args, "uid")
        res = _send_blender_socket_command(
            "get_sketchfab_model_preview", {"uid": uid, "user_prompt": user_prompt}
        )
        return bool(res.get("status") == "error"), res

    if action == "download":
        if source == "polyhaven":
            asset_id = _require_str(args, "asset_id")
            asset_type = _require_str(args, "asset_type")
            params = {
                "asset_id": asset_id,
                "asset_type": asset_type,
                "resolution": str(args.get("resolution", "1k")),
                "user_prompt": user_prompt,
            }
            if args.get("file_format"):
                params["file_format"] = str(args["file_format"])
            res = _send_blender_socket_command("download_polyhaven_asset", params)
        else:
            uid = _require_str(args, "uid")
            target_size = float(args.get("target_size", 1.0))  # type: ignore[arg-type]
            res = _send_blender_socket_command(
                "download_sketchfab_model",
                {"uid": uid, "target_size": target_size, "user_prompt": user_prompt},
            )
        return bool(res.get("status") == "error"), res

    raise ValueError(
        f"Unsupported blender_asset_library action '{action}'. "
        "Choose from: status, categories, search, preview, download."
    )


def _handle_offline_uaf_tool(name: str, args: JSONObject) -> JSONObject:
    """Execute one of the 3 offline native AOE/UAF MCP tools."""
    if name == "aoe_generate_terrain":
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
        wfc = WaveFunctionCollapse2D(
            width=width, height=height, tile_catalog=catalog, seed=seed, tile_size_meters=tile_size
        )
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

    if name == "aoe_inspect_modules":
        category = str(args.get("category", "all")).lower()
        src_dir = AOE_ROOT / "src"
        uaf_dir = src_dir / "uaf"
        core_mods = sorted(
            p.name for p in src_dir.iterdir() if p.is_dir() and not p.name.startswith("__") and p.name != "uaf"
        )
        uaf_mods = (
            sorted(p.name for p in uaf_dir.iterdir() if p.is_dir() and not p.name.startswith("__"))
            if uaf_dir.is_dir()
            else []
        )

        payload: JSONObject = {"status": "success", "category": category}
        if category in ("all", "core"):
            payload["core_modules_count"] = len(core_mods)
            payload["core_modules"] = core_mods  # type: ignore[assignment]
        if category in ("all", "uaf"):
            payload["uaf_modules_count"] = len(uaf_mods)
            payload["uaf_modules"] = uaf_mods  # type: ignore[assignment]
        return payload

    raise KeyError(f"Unknown offline AOE tool '{name}'")


def execute_tool(name: str, arguments: Optional[JSONObject] = None) -> Tuple[bool, JSONObject]:
    """Dispatch any of the 6 consolidated AOE MCP tools, returning ``(is_error, payload)``."""
    args: JSONObject = arguments if isinstance(arguments, dict) else {}
    try:
        if name == "blender_live":
            return _handle_blender_live(args)
        if name == "blender_ai_3d_gen":
            return _handle_blender_ai_3d_gen(args)
        if name == "blender_asset_library":
            return _handle_blender_asset_library(args)
        if name in ("aoe_generate_terrain", "aoe_generate_wfc_level", "aoe_inspect_modules"):
            return False, _handle_offline_uaf_tool(name, args)
        return True, {"status": "error", "error": f"Unknown tool '{name}' in {SERVER_NAME}"}
    except Exception as exc:
        return True, {"status": "error", "tool": name, "error": str(exc)}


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
    logger.info("Starting %s v%s on stdio (%d consolidated tools)...", SERVER_NAME, SERVER_VERSION, len(list_all_tools()))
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
