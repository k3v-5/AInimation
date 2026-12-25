"""Comprehensive verification suite for v2 MCP Consolidation (40 tools, zero legacy flags).

Covers:
1. Full MCP JSON-RPC 2.0 stdio compliance for ``backend/main.py`` (8 consolidated tools,
   with Literal enum JSON Schema reflection and ZERO ``--legacy-6`` / ``--legacy-tools``).
2. Full MCP JSON-RPC 2.0 stdio compliance for ``packages/asset-orchestration-engine/mcp/server.py``
   (6 consolidated AOE+UAF tools, including offline WFC solving, module inspection, and bridge health).
3. Consolidated tool behavior & guardrails: ``monorepo_inspect``, ``execute_blender_generator``
   (``list`` / ``dry_run`` / path-traversal rejection), ``auto_rig`` Mixamo 21-bone rig,
   ``image_to_3d`` / ``render_video`` boundaries, and ``BlenderAdapter`` path sanitization.
4. TypeScript/JavaScript consolidation parity across ``adobe-suite`` (8 tools, Zero-Any),
   ``motion-vfx`` (12 tools, Zero-Any, zero legacy bridge), and ``stykanimate-mcp`` (6 tools).
5. Zero-drift documentation parity: all 40 consolidated MCP tools MUST appear in both
   ``README.md`` and ``docs/MCP_CATALOG.md``.
"""

from __future__ import annotations

import json
from pathlib import Path
import re
import subprocess
import sys

import pytest

from backend.blender.adapter import _sanitize_scene_stem
from backend.main import handle_mcp_payload
from backend.mcp import (
    BlenderGeneratorResult,
    EnvironmentHealthReport,
    MCPToolDetail,
    auto_rig,
    execute_blender_generator,
    get_unified_registry,
    image_to_3d,
    mcp_server,
    monorepo_inspect,
    render_video,
)

MONOREPO_ROOT = Path(__file__).resolve().parents[2]
AOE_SERVER_PY = MONOREPO_ROOT / "packages" / "asset-orchestration-engine" / "mcp" / "server.py"


def test_ianimation_mcp_jsonrpc_protocol_and_8_consolidated_tools() -> None:
    """backend.main MCP handler must speak JSON-RPC 2.0, expose 8 consolidated tools with enum schemas, and zero legacy flags."""
    main_src = (MONOREPO_ROOT / "backend" / "main.py").read_text(encoding="utf-8")
    assert "--legacy-6" not in main_src
    assert "--legacy-tools" not in main_src

    init_resp = handle_mcp_payload(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        mcp_server,
    )
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "ianimation-3d"  # type: ignore[index]

    assert (
        handle_mcp_payload(
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            mcp_server,
        )
        is None
    )

    ping_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 2, "method": "ping"}, mcp_server)
    assert ping_resp == {"jsonrpc": "2.0", "id": 2, "result": {}}

    list_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}, mcp_server)
    assert list_resp is not None
    tools = list_resp["result"]["tools"]  # type: ignore[index]
    assert len(tools) == 8
    tool_by_name = {t["name"]: t for t in tools}
    assert set(tool_by_name.keys()) == {
        "analyze_audio",
        "image_to_3d",
        "auto_rig",
        "extract_mocap",
        "build_scene",
        "render_video",
        "execute_blender_generator",
        "monorepo_inspect",
    }
    # Verify Literal annotations reflect into JSON Schema enums
    inspect_action_schema = tool_by_name["monorepo_inspect"]["inputSchema"]["properties"]["action"]
    assert set(inspect_action_schema["enum"]) == {"health", "subsystems", "search", "describe"}
    gen_action_schema = tool_by_name["execute_blender_generator"]["inputSchema"]["properties"]["action"]
    assert set(gen_action_schema["enum"]) == {"run", "dry_run", "list"}

    # Execute consolidated monorepo_inspect via JSON-RPC tools/call
    call_resp = handle_mcp_payload(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "monorepo_inspect",
                "arguments": {"action": "describe", "tool_name": "adobe_puppet_build"},
            },
        },
        mcp_server,
    )
    assert call_resp is not None
    assert call_resp["result"]["isError"] is False  # type: ignore[index]
    parsed = json.loads(call_resp["result"]["content"][0]["text"])  # type: ignore[index]
    assert parsed["subsystem_id"] == "adobe-animation-mcp"

    err_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 5, "method": "nonexistent/method"}, mcp_server)
    assert err_resp is not None
    assert err_resp["error"]["code"] == -32601  # type: ignore[index]


def test_aoe_mcp_stdio_server_6_consolidated_tools() -> None:
    """AOE MCP server must expose 6 consolidated tools over live JSON-RPC 2.0 stdio with zero legacy flags."""
    aoe_src = AOE_SERVER_PY.read_text(encoding="utf-8")
    assert "--legacy-tools" not in aoe_src

    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "aoe_inspect_modules", "arguments": {"category": "uaf"}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {
                "name": "aoe_generate_wfc_level",
                "arguments": {
                    "width": 5,
                    "height": 5,
                    "seed": 11,
                    "output_path": "outputs/cache/test_aoe_wfc_v2.json",
                },
            },
        },
        {
            "jsonrpc": "2.0",
            "id": 5,
            "method": "tools/call",
            "params": {
                "name": "blender_live",
                "arguments": {"action": "bridge_health", "port": 9876, "timeout_seconds": 0.3},
            },
        },
    ]
    stdin_payload = "\n".join(json.dumps(r) for r in requests) + "\n"
    proc = subprocess.run(
        [sys.executable, str(AOE_SERVER_PY)],
        input=stdin_payload,
        capture_output=True,
        text=True,
        timeout=30,
        check=True,
    )
    responses = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
    assert len(responses) == 5
    assert responses[0]["result"]["serverInfo"]["name"] == "aoe-blender-mcp"

    aoe_tools = responses[1]["result"]["tools"]
    assert len(aoe_tools) == 6
    assert {t["name"] for t in aoe_tools} == {
        "blender_live",
        "blender_ai_3d_gen",
        "blender_asset_library",
        "aoe_generate_terrain",
        "aoe_generate_wfc_level",
        "aoe_inspect_modules",
    }
    # Verify every parameter in all 6 tools has a non-empty description
    for tool in aoe_tools:
        for pname, pval in tool["inputSchema"]["properties"].items():
            assert pval.get("description"), f"Missing description on {tool['name']}:{pname}"

    assert responses[2]["result"]["isError"] is False
    uaf_data = json.loads(responses[2]["result"]["content"][0]["text"])
    assert uaf_data["uaf_modules_count"] >= 20

    assert responses[3]["result"]["isError"] is False
    wfc_data = json.loads(responses[3]["result"]["content"][0]["text"])
    assert wfc_data["total_tiles_solved"] == 25
    wfc_out = Path(wfc_data["output_path"])
    assert wfc_out.is_file()
    wfc_out.unlink(missing_ok=True)

    assert responses[4]["result"]["isError"] is False
    bridge_data = json.loads(responses[4]["result"]["content"][0]["text"])
    assert bridge_data["status"] in ("online", "offline")


def test_core_tool_upgrades_and_guardrails(tmp_path: Path) -> None:
    """Verify Mixamo 21-bone rig, boundary guards, path sanitization, monorepo_inspect, and Blender generator actions."""
    dummy_glb = tmp_path / "hero.glb"
    dummy_glb.write_bytes(b"glTF\x02\x00\x00\x00\x18\x00\x00\x00\x00\x00\x00\x00JSON\x00\x00\x00\x00BIN\x00")
    rig_res = auto_rig(str(dummy_glb), skeleton_type="mixamo", output_path=str(tmp_path / "hero_mixamo.glb"))
    assert rig_res.success is True
    assert rig_res.bone_count == 21
    assert "mixamorig:Hips" in rig_res.hierarchy

    with pytest.raises(ValueError, match="texture_resolution"):
        image_to_3d(str(dummy_glb), texture_resolution=16)

    with pytest.raises(ValueError, match="resolution"):
        render_video("/Game/Seq", "out.mp4", resolution="bad_res")

    with pytest.raises(ValueError, match="fps"):
        render_video("/Game/Seq", "out.mp4", fps=999)

    assert ".." not in _sanitize_scene_stem("../../evil_scene")
    assert "/" not in _sanitize_scene_stem("dir/evil")

    # monorepo_inspect across all 5 consolidated MCP servers
    for tool_name, expected_sub in [
        ("image_to_3d", "ianimation-3d"),
        ("adobe_puppet_build", "adobe-animation-mcp"),
        ("ae_vfx_film_rhythm_type", "after-effects-motion-engine"),
        ("styk_pose", "stykanimate-mcp"),
        ("blender_ai_3d_gen", "aoe-blender-mcp"),
        ("aoe_generate_terrain", "aoe-blender-mcp"),
    ]:
        detail = monorepo_inspect(action="describe", tool_name=tool_name)
        assert isinstance(detail, MCPToolDetail)
        assert detail.subsystem_id == expected_sub

    # execute_blender_generator list + dry_run + path-traversal rejection
    list_res = execute_blender_generator(action="list", category="exporters")
    assert list_res.status == "listed"
    assert len(list_res.available_scripts) == 9

    gen_res = execute_blender_generator(action="dry_run", script_name="generar_material_test_bench_v5.py")
    assert isinstance(gen_res, BlenderGeneratorResult)
    assert gen_res.status == "dry_run_ok"
    assert gen_res.syntax_valid is True
    assert "--factory-startup" in gen_res.command

    with pytest.raises(ValueError, match="Path traversal rejected"):
        execute_blender_generator(action="dry_run", script_name="../../backend/main.py")

    health = monorepo_inspect(action="health")
    assert isinstance(health, EnvironmentHealthReport)
    assert health.monorepo_valid is True
    assert health.total_subsystems == 6
    assert health.total_mcp_tools == 40
    assert health.total_procedural_generators == 83
    assert any(r.name == "python" and r.available for r in health.runtimes)


def test_node_ts_servers_consolidated_and_zero_legacy() -> None:
    """Verify exact consolidated tool counts & Zero-Any across adobe-suite (8), motion-vfx (12), and stykanimate-mcp (6)."""
    # 1. adobe-suite: 8 consolidated tools, Zero-Any, version 5.0.0, no blenderTools exposed
    adobe_index = (MONOREPO_ROOT / "packages/adobe-suite/src/index.ts").read_text(encoding="utf-8")
    adobe_tools = (MONOREPO_ROOT / "packages/adobe-suite/src/tools/consolidatedTools.ts").read_text(encoding="utf-8")
    assert ": any" not in adobe_index
    assert ": any" not in adobe_tools
    assert "blenderTools" not in adobe_index
    assert "5.0.0" in adobe_index
    adobe_names = re.findall(r"^\s{4}name:\s*'([a-zA-Z0-9_-]+)'", adobe_tools, re.M)
    assert len(adobe_names) == 8

    adobe_pkg = json.loads((MONOREPO_ROOT / "packages/adobe-suite/package.json").read_text(encoding="utf-8"))
    assert adobe_pkg["version"] == "5.0.0"

    # 2. motion-vfx: 12 consolidated tools, Zero-Any, .ts/.js startup, no registerLegacyAEBridge
    mv_index = (MONOREPO_ROOT / "packages/motion-vfx/src/index.ts").read_text(encoding="utf-8")
    mv_reg = (MONOREPO_ROOT / "packages/motion-vfx/src/mcp/registry.ts").read_text(encoding="utf-8")
    mv_bridge = (MONOREPO_ROOT / "packages/motion-vfx/src/mcp/bridge/ae-bridge.ts").read_text(encoding="utf-8")
    assert 'endsWith("index.ts")' in mv_index
    assert 'endsWith("index.js")' in mv_index
    assert "registerLegacyAEBridge" not in mv_reg
    assert "registerLegacyAEBridge" not in mv_bridge
    assert ": any" not in mv_reg
    assert "z.any()" not in mv_reg
    mv_names = re.findall(r'server\.tool\(\s*"([a-zA-Z0-9_-]+)"', mv_reg)
    assert len(mv_names) == 12

    # 3. stykanimate-mcp: 6 consolidated tools in server.js
    styk_srv = (MONOREPO_ROOT / "packages/stick-animator/stykanimate-mcp/src/server.js").read_text(encoding="utf-8")
    styk_names = re.findall(r"registerGuarded\(\s*'([a-zA-Z0-9_-]+)'", styk_srv)
    assert len(styk_names) == 6
    assert "--legacy-tools" not in styk_srv


def test_zero_drift_documentation_parity_all_40_consolidated_tools() -> None:
    """Every single one of the 40 consolidated MCP tools across all 5 MCP servers must appear in README.md and docs/MCP_CATALOG.md."""
    reg = get_unified_registry()
    readme_txt = (MONOREPO_ROOT / "README.md").read_text(encoding="utf-8")
    catalog_txt = (MONOREPO_ROOT / "docs/MCP_CATALOG.md").read_text(encoding="utf-8")

    missing_in_readme = []
    missing_in_catalog = []
    total_checked = 0

    for sub in reg.list_subsystems():
        if sub.id == "blender-procedural-lab":
            continue
        for tool in sub.tools:
            total_checked += 1
            token = f"`{tool.name}`"
            if token not in readme_txt:
                missing_in_readme.append(f"{sub.id}:{tool.name}")
            if token not in catalog_txt:
                missing_in_catalog.append(f"{sub.id}:{tool.name}")

    assert total_checked == 40
    assert missing_in_readme == [], f"Undocumented tools in README.md: {missing_in_readme}"
    assert missing_in_catalog == [], f"Undocumented tools in docs/MCP_CATALOG.md: {missing_in_catalog}"
