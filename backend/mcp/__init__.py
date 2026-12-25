"""
FastMCP Package for IANIMATION.

Provides the 8 consolidated 3D/UE5/Blender production & monorepo gateway tools,
Human-in-the-Loop plan engine, and MCP JSON-RPC 2.0 protocol server.
"""

from backend.mcp.plan_engine import PlanEngine
from backend.mcp.server import FastMCPServer, mcp_server, unified_mcp_server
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
    monorepo_inspect,
    render_video,
    search_monorepo_tools,
)
from backend.mcp.unified_registry import (
    BlenderGeneratorResult,
    EnvironmentHealthReport,
    MCPToolDetail,
    SubsystemDomain,
    UnifiedAnimationRegistry,
    get_unified_registry,
)

__all__ = [
    "PlanEngine",
    "FastMCPServer",
    "mcp_server",
    "unified_mcp_server",
    "SubsystemDomain",
    "UnifiedAnimationRegistry",
    "get_unified_registry",
    "MCPToolDetail",
    "EnvironmentHealthReport",
    "BlenderGeneratorResult",
    "analyze_audio",
    "image_to_3d",
    "auto_rig",
    "extract_mocap",
    "build_scene",
    "build_ue5_scene",
    "render_video",
    "monorepo_inspect",
    "list_monorepo_subsystems",
    "search_monorepo_tools",
    "describe_monorepo_tool",
    "check_environment_health",
    "execute_blender_generator",
]
