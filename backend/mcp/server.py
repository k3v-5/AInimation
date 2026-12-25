"""
FastMCP Server Instance and Protocol Server for IANIMATION.

Exposes the 8 consolidated 3D/UE5/Blender production & monorepo gateway tools
with automatic JSON Schema generation (including Literal enum reflection),
strict validation, and telemetry streaming.

100% Zero-Any compliant with strict Pydantic model return types.
"""

from __future__ import annotations

import inspect
import logging
import re
from typing import Callable, Dict, List, Literal, Optional, Union, get_args, get_origin, get_type_hints

from backend.core.models import (
    AudioAnalysisResult,
    AutoRigResult,
    ImageTo3DResult,
    MocapResult,
    RenderResult,
    SceneBuildResult,
    StrictBaseModel,
)
from backend.mcp.tools import (
    analyze_audio,
    auto_rig,
    build_scene,
    execute_blender_generator,
    extract_mocap,
    image_to_3d,
    monorepo_inspect,
    render_video,
)
from backend.mcp.unified_registry import (
    BlenderGeneratorResult,
    EnvironmentHealthReport,
    MCPToolDetail,
    MonorepoIntegrityReport,
    MonorepoToolSearchResult,
)

logger = logging.getLogger("ianimation.mcp.server")

# Strict Type Definitions (Zero-Any Policy)
MCPToolResult = Union[
    AudioAnalysisResult,
    ImageTo3DResult,
    AutoRigResult,
    MocapResult,
    SceneBuildResult,
    RenderResult,
    MonorepoIntegrityReport,
    MonorepoToolSearchResult,
    MCPToolDetail,
    EnvironmentHealthReport,
    BlenderGeneratorResult,
    StrictBaseModel,
]
MCPToolCallable = Callable[..., MCPToolResult]
MCPParamScalar = Union[str, int, float, bool, None]
MCPParamValue = Union[
    MCPParamScalar,
    List[str],
    List[int],
    List[float],
    Dict[str, MCPParamScalar],
    Dict[str, Union[str, int, float, bool, None, List[Dict[str, float]], Dict[str, Union[str, float, bool]]]],
]
SchemaValue = Union[str, int, float, bool, None, List[str], Dict[str, "SchemaValue"]]
ToolSchemaDict = Dict[str, SchemaValue]


def _annotation_to_json_schema(annotation: object) -> Dict[str, SchemaValue]:
    """Map Python typing annotation (including Literal enums) to JSON Schema fragment."""
    origin = get_origin(annotation)
    if origin is Literal:
        values = [str(v) for v in get_args(annotation)]
        return {"type": "string", "enum": values}
    if annotation is str:
        return {"type": "string"}
    if annotation is bool:
        return {"type": "boolean"}
    if annotation is int:
        return {"type": "integer"}
    if annotation is float:
        return {"type": "number"}
    if origin is list:
        return {"type": "array"}
    if origin is dict:
        return {"type": "object"}
    if origin is Union:
        non_none = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(non_none) == 1:
            return _annotation_to_json_schema(non_none[0])
        if any(
            get_origin(arg) is dict or (isinstance(arg, type) and issubclass(arg, StrictBaseModel))
            for arg in non_none
        ):
            return {"type": "object"}
        return {"type": "string"}
    if isinstance(annotation, type) and issubclass(annotation, StrictBaseModel):
        return {"type": "object"}
    return {"type": "string"}


def _parse_arg_descriptions(docstring: str) -> Dict[str, str]:
    """Extract parameter descriptions from Google-style Args: docstring blocks."""
    descs: Dict[str, str] = {}
    in_args = False
    for raw_line in docstring.splitlines():
        stripped = raw_line.strip()
        if stripped == "Args:":
            in_args = True
            continue
        if in_args:
            if stripped in ("Returns:", "Raises:", "Example:", "Examples:") or not stripped:
                if stripped in ("Returns:", "Raises:"):
                    break
                continue
            m = re.match(r"^([a-zA-Z_][a-zA-Z0-9_]*)\s*:\s*(.+)$", stripped)
            if m:
                descs[m.group(1)] = m.group(2).strip()
    return descs


class FastMCPServer:
    """
    Model Context Protocol Server implementation for IANIMATION consolidated tools.
    """

    def __init__(self, server_name: str = "ianimation-3d") -> None:
        self.server_name: str = server_name
        self.tools: Dict[str, MCPToolCallable] = {}
        self._register_consolidated_tools()

    def _register_consolidated_tools(self) -> None:
        self.register_tool("analyze_audio", analyze_audio)
        self.register_tool("image_to_3d", image_to_3d)
        self.register_tool("auto_rig", auto_rig)
        self.register_tool("extract_mocap", extract_mocap)
        self.register_tool("build_scene", build_scene)
        self.register_tool("render_video", render_video)
        self.register_tool("execute_blender_generator", execute_blender_generator)
        self.register_tool("monorepo_inspect", monorepo_inspect)

    def register_tool(self, name: str, func: MCPToolCallable) -> None:
        """Register a callable tool by name."""
        self.tools[name] = func

    def call_tool(self, name: str, **kwargs: MCPParamValue) -> MCPToolResult:
        """Execute a registered tool directly with dual-invocation parity."""
        if name not in self.tools:
            raise KeyError(f"Tool '{name}' is not registered in FastMCP server")
        return self.tools[name](**kwargs)

    def list_tools(self) -> List[str]:
        """List all available consolidated tool names."""
        return list(self.tools.keys())

    def get_tool_schema(self, name: str) -> ToolSchemaDict:
        """Generate an MCP-compliant JSON Schema descriptor for a registered tool."""
        if name not in self.tools:
            raise KeyError(f"Tool '{name}' is not registered in FastMCP server")
        func = self.tools[name]
        doc = inspect.getdoc(func) or f"Execute {name}"
        summary_line = doc.splitlines()[0].strip()
        arg_descs = _parse_arg_descriptions(doc)

        try:
            hints = get_type_hints(func)
        except Exception:
            hints = {}

        sig = inspect.signature(func)
        properties: Dict[str, SchemaValue] = {}
        required: List[str] = []

        for pname, param in sig.parameters.items():
            ann = hints.get(pname, param.annotation)
            prop: Dict[str, SchemaValue] = {
                **_annotation_to_json_schema(ann),
                "description": arg_descs.get(pname, f"Parameter '{pname}' for {name}."),
            }
            if param.default is inspect.Parameter.empty:
                required.append(pname)
            elif isinstance(param.default, (str, int, float, bool)) or param.default is None:
                prop["default"] = param.default
            properties[pname] = prop

        input_schema: Dict[str, SchemaValue] = {
            "type": "object",
            "properties": properties,
            "required": required,
            "additionalProperties": False,
        }
        return {
            "name": name,
            "description": summary_line,
            "inputSchema": input_schema,
        }

    def get_all_tool_schemas(self) -> List[ToolSchemaDict]:
        """Return MCP-compliant tool descriptors with JSON Schema for every registered tool."""
        return [self.get_tool_schema(name) for name in self.list_tools()]


# Single canonical consolidated server instance (8 robust MCP tools, zero legacy flags)
mcp_server = FastMCPServer(server_name="ianimation-3d")
unified_mcp_server = mcp_server
