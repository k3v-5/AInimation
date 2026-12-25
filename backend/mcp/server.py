"""
FastMCP Server Instance and Protocol Server for IANIMATION.

Exposes the 6 atomic core tools on ``mcp_server`` (retrocompatible default) and all
12 unified gateway tools on ``unified_mcp_server`` with automatic JSON Schema generation,
strict validation, and telemetry streaming.

100% Zero-Any compliant with strict Pydantic model return types.
"""

from __future__ import annotations

import inspect
import logging
import re
from typing import Callable, Dict, List, Optional, Union, get_args, get_origin, get_type_hints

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
    build_ue5_scene,
    check_environment_health,
    describe_monorepo_tool,
    execute_blender_generator,
    extract_mocap,
    image_to_3d,
    list_monorepo_subsystems,
    render_video,
    search_monorepo_tools,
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


def _annotation_to_json_type(annotation: object) -> str:
    """Map Python typing annotation to JSON Schema primitive/container type."""
    if annotation is str:
        return "string"
    if annotation is bool:
        return "boolean"
    if annotation is int:
        return "integer"
    if annotation is float:
        return "number"
    origin = get_origin(annotation)
    if origin is list:
        return "array"
    if origin is dict:
        return "object"
    if origin is Union:
        non_none = [arg for arg in get_args(annotation) if arg is not type(None)]
        if len(non_none) == 1:
            return _annotation_to_json_type(non_none[0])
        if any(get_origin(arg) is dict or (isinstance(arg, type) and issubclass(arg, StrictBaseModel)) for arg in non_none):
            return "object"
        return "string"
    if isinstance(annotation, type) and issubclass(annotation, StrictBaseModel):
        return "object"
    return "string"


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
    Model Context Protocol Server implementation for IANIMATION orchestrator tools.
    """

    def __init__(
        self,
        server_name: str = "ianimation-orchestrator",
        include_monorepo_discovery: bool = False,
    ) -> None:
        self.server_name: str = server_name
        self.tools: Dict[str, MCPToolCallable] = {}
        self._register_default_tools(include_monorepo_discovery=include_monorepo_discovery)

    def _register_default_tools(self, include_monorepo_discovery: bool = False) -> None:
        self.register_tool("analyze_audio", analyze_audio)
        self.register_tool("image_to_3d", image_to_3d)
        self.register_tool("auto_rig", auto_rig)
        self.register_tool("extract_mocap", extract_mocap)
        self.register_tool("build_ue5_scene", build_ue5_scene)
        self.register_tool("render_video", render_video)
        if include_monorepo_discovery:
            self.register_tool("build_scene", build_scene)
            self.register_tool("list_monorepo_subsystems", list_monorepo_subsystems)
            self.register_tool("search_monorepo_tools", search_monorepo_tools)
            self.register_tool("describe_monorepo_tool", describe_monorepo_tool)
            self.register_tool("check_environment_health", check_environment_health)
            self.register_tool("execute_blender_generator", execute_blender_generator)

    def register_tool(self, name: str, func: MCPToolCallable) -> None:
        """Register a callable tool by name."""
        self.tools[name] = func

    def call_tool(self, name: str, **kwargs: MCPParamValue) -> MCPToolResult:
        """Execute a registered tool directly with dual-invocation parity."""
        if name not in self.tools:
            raise KeyError(f"Tool '{name}' is not registered in FastMCP server")
        return self.tools[name](**kwargs)

    def list_tools(self) -> List[str]:
        """List all available tool names."""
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
                "type": _annotation_to_json_type(ann),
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


# Global default instances (preserving exact 6-tool default contract on mcp_server)
mcp_server = FastMCPServer()
unified_mcp_server = FastMCPServer(
    server_name="ianimation-unified-gateway",
    include_monorepo_discovery=True,
)
