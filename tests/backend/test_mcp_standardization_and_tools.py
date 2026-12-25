"""Comprehensive verification suite for MCP standardization, tool upgrades, and documentation parity.

Covers:
1. Full MCP JSON-RPC 2.0 stdio compliance for ``backend/main.py`` (12 unified tools) and
   ``packages/asset-orchestration-engine/mcp/server.py`` (26 AOE+UAF tools).
2. Automated JSON Schema generation on ``FastMCPServer`` and enriched AOE schemas (0 empty descriptions).
3. Upgraded core tools: ``image_to_3d`` validation, ``auto_rig`` Mixamo 21-bone rig, ``render_video``
   guards, ``BlenderAdapter`` path sanitization & ``--factory-startup``, ``describe_monorepo_tool``,
   ``check_environment_health``, and ``execute_blender_generator``.
4. TypeScript entrypoint fixes (``motion-vfx/src/index.ts`` ``.ts`` boot + ``adobe-suite/src/index.ts`` Zero-Any).
5. Zero-drift documentation parity: every single one of the 174 MCP tools MUST appear in both
   ``README.md`` and ``docs/MCP_CATALOG.md``.
"""

from __future__ import annotations

import json
from pathlib import Path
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
    check_environment_health,
    describe_monorepo_tool,
    execute_blender_generator,
    get_unified_registry,
    image_to_3d,
    render_video,
    unified_mcp_server,
)

MONOREPO_ROOT = Path(__file__).resolve().parents[2]
AOE_SERVER_PY = MONOREPO_ROOT / "packages" / "asset-orchestration-engine" / "mcp" / "server.py"
AOE_SCHEMAS_DIR = MONOREPO_ROOT / "packages" / "asset-orchestration-engine" / "mcp" / "blender" / "schemas"


def test_ianimation_mcp_jsonrpc_protocol_and_schemas() -> None:
    """backend.main MCP handler must speak JSON-RPC 2.0 and expose valid schemas for all 12 tools."""
    init_resp = handle_mcp_payload(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        unified_mcp_server,
    )
    assert init_resp is not None
    assert init_resp["result"]["serverInfo"]["name"] == "ianimation-unified-gateway"  # type: ignore[index]

    assert (
        handle_mcp_payload(
            {"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}},
            unified_mcp_server,
        )
        is None
    )

    ping_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 2, "method": "ping"}, unified_mcp_server)
    assert ping_resp == {"jsonrpc": "2.0", "id": 2, "result": {}}

    list_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 3, "method": "tools/list"}, unified_mcp_server)
    assert list_resp is not None
    tools = list_resp["result"]["tools"]  # type: ignore[index]
    assert len(tools) == 12
    for t in tools:
        assert t["name"]
        assert t["description"]
        assert t["inputSchema"]["type"] == "object"
        assert isinstance(t["inputSchema"]["properties"], dict)

    call_resp = handle_mcp_payload(
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "describe_monorepo_tool", "arguments": {"tool_name": "ch_scaffold_puppet"}},
        },
        unified_mcp_server,
    )
    assert call_resp is not None
    assert call_resp["result"]["isError"] is False  # type: ignore[index]
    parsed = json.loads(call_resp["result"]["content"][0]["text"])  # type: ignore[index]
    assert parsed["subsystem_id"] == "adobe-animation-mcp"

    err_resp = handle_mcp_payload({"jsonrpc": "2.0", "id": 5, "method": "nonexistent/method"}, unified_mcp_server)
    assert err_resp is not None
    assert err_resp["error"]["code"] == -32601  # type: ignore[index]


def test_aoe_mcp_stdio_server_and_enriched_schemas(tmp_path: Path) -> None:
    """AOE MCP server must expose 26 valid tools over live JSON-RPC 2.0 stdio with 0 empty parameter descriptions."""
    # Verify all 22 on-disk JSON schemas are normalized with parameter descriptions
    schema_files = sorted(AOE_SCHEMAS_DIR.glob("*.json"))
    assert len(schema_files) == 22
    for sf in schema_files:
        data = json.loads(sf.read_text(encoding="utf-8"))
        desc = data.get("description", "")
        assert desc and not desc.startswith("\n"), f"Unnormalized description in {sf.name}"
        for pname, pval in data.get("parameters", {}).get("properties", {}).items():
            assert pval.get("description"), f"Missing parameter description for {sf.name}:{pname}"

    # Drive real subprocess over stdin/stdout JSON-RPC 2.0
    requests = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "aoe_inspect_world_modules", "arguments": {"category": "uaf"}},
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
                    "output_path": "outputs/cache/test_aoe_wfc_mcp.json",
                },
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
    assert len(responses) == 4
    assert responses[0]["result"]["serverInfo"]["name"] == "aoe-blender-mcp"
    assert len(responses[1]["result"]["tools"]) == 26
    assert responses[2]["result"]["isError"] is False
    uaf_data = json.loads(responses[2]["result"]["content"][0]["text"])
    assert uaf_data["uaf_modules_count"] >= 20
    assert responses[3]["result"]["isError"] is False
    wfc_data = json.loads(responses[3]["result"]["content"][0]["text"])
    assert wfc_data["total_tiles_solved"] == 25
    wfc_out = Path(wfc_data["output_path"])
    assert wfc_out.is_file()
    wfc_out.unlink(missing_ok=True)


def test_core_tool_upgrades_and_guardrails(tmp_path: Path) -> None:
    """Verify Mixamo 21-bone rig, boundary guards, path sanitization, health check, and Blender generator dry-run."""
    # 1. Mixamo canonical 21-bone rig
    dummy_glb = tmp_path / "hero.glb"
    dummy_glb.write_bytes(b"glTF\x02\x00\x00\x00\x18\x00\x00\x00\x00\x00\x00\x00JSON\x00\x00\x00\x00BIN\x00")
    rig_res = auto_rig(str(dummy_glb), skeleton_type="mixamo", output_path=str(tmp_path / "hero_mixamo.glb"))
    assert rig_res.success is True
    assert rig_res.bone_count == 21
    assert "mixamorig:Hips" in rig_res.hierarchy

    # 2. Numeric & resolution boundary validation
    with pytest.raises(ValueError, match="texture_resolution"):
        image_to_3d(str(dummy_glb), texture_resolution=16)

    with pytest.raises(ValueError, match="resolution"):
        render_video("/Game/Seq", "out.mp4", resolution="bad_res")

    with pytest.raises(ValueError, match="fps"):
        render_video("/Game/Seq", "out.mp4", fps=999)

    # 3. BlenderAdapter level_name path traversal sanitization
    assert ".." not in _sanitize_scene_stem("../../evil_scene")
    assert "/" not in _sanitize_scene_stem("dir/evil")

    # 4. describe_monorepo_tool across engines
    for tool_name, expected_sub in [
        ("image_to_3d", "ianimation-3d"),
        ("ch_scaffold_puppet", "adobe-animation-mcp"),
        ("apply_brutalist_kinetic_title", "after-effects-motion-engine"),
        ("pose_ik_set", "stykanimate-mcp"),
        ("generate_hunyuan3d_model", "aoe-blender-mcp"),
        ("aoe_generate_macro_landscape", "aoe-blender-mcp"),
    ]:
        detail = describe_monorepo_tool(tool_name)
        assert isinstance(detail, MCPToolDetail)
        assert detail.subsystem_id == expected_sub

    # 5. execute_blender_generator dry-run + path-traversal rejection
    gen_res = execute_blender_generator("generar_material_test_bench_v5.py", dry_run=True)
    assert isinstance(gen_res, BlenderGeneratorResult)
    assert gen_res.status == "dry_run_ok"
    assert gen_res.syntax_valid is True
    assert "--factory-startup" in gen_res.command

    with pytest.raises(ValueError, match="Path traversal rejected"):
        execute_blender_generator("../../backend/main.py", dry_run=True)

    # 6. Environment health check
    health = check_environment_health()
    assert isinstance(health, EnvironmentHealthReport)
    assert health.monorepo_valid is True
    assert health.total_subsystems == 6
    assert health.total_mcp_tools == 174
    assert any(r.name == "python" and r.available for r in health.runtimes)


def test_typescript_entrypoints_standardized() -> None:
    """Verify motion-vfx supports tsx .ts startup and adobe-suite index.ts complies with Zero-Any & version 4.2.0."""
    mv_index = (MONOREPO_ROOT / "packages/motion-vfx/src/index.ts").read_text(encoding="utf-8")
    assert 'endsWith("index.ts")' in mv_index
    assert 'endsWith("index.js")' in mv_index

    adobe_index = (MONOREPO_ROOT / "packages/adobe-suite/src/index.ts").read_text(encoding="utf-8")
    assert ": any" not in adobe_index
    assert "4.2.0" in adobe_index

    adobe_pkg = json.loads((MONOREPO_ROOT / "packages/adobe-suite/package.json").read_text(encoding="utf-8"))
    assert adobe_pkg["version"] == "4.2.0"


def test_zero_drift_documentation_parity_all_174_tools() -> None:
    """Every single registered MCP tool across all 5 MCP servers must be documented in README.md and docs/MCP_CATALOG.md."""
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

    assert total_checked == 174
    assert missing_in_readme == [], f"Undocumented tools in README.md: {missing_in_readme}"
    assert missing_in_catalog == [], f"Undocumented tools in docs/MCP_CATALOG.md: {missing_in_catalog}"
