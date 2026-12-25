"""Automated Integrity & Discovery Test Suite for Unified IANIMATION Monorepo.

Verifies:
1. All 5 unified subsystems exist under packages/ with non-empty READMEs.
2. Zero corrupted/blank/null-filled files anywhere in packages/.
3. UnifiedAnimationRegistry reports exact verified counts (6 subsystems,
   40 consolidated MCP tools, 83 canonical procedural Blender scripts).
4. Cross-domain tool discovery and MCP invocation via unified_mcp_server.
5. Master AI documentation (AGENTS.md, docs/*, mcp_servers.config.json) validity.
6. Path-traversal boundary enforcement.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from backend.mcp import (
    FastMCPServer,
    SubsystemDomain,
    UnifiedAnimationRegistry,
    get_unified_registry,
    mcp_server,
    monorepo_inspect,
    unified_mcp_server,
)
from backend.mcp.unified_registry import (
    IGNORED_SCAN_DIRS,
    MonorepoIntegrityReport,
    MonorepoToolSearchResult,
    _confine_to_root,
    _iter_clean_files,
)

MONOREPO_ROOT = Path(__file__).resolve().parents[2]
PACKAGES_DIR = MONOREPO_ROOT / "packages"


def test_monorepo_packages_and_readmes_exist() -> None:
    """Every unified subsystem directory and its README.md must exist and be non-empty."""
    expected_packages = [
        "3d-ai-engine",
        "adobe-suite",
        "motion-vfx",
        "stick-animator",
        "blender-procedural-lab",
        "asset-orchestration-engine",
    ]
    for pkg in expected_packages:
        pkg_dir = PACKAGES_DIR / pkg
        readme = pkg_dir / "README.md"
        assert pkg_dir.is_dir(), f"Missing unified package directory: {pkg_dir}"
        assert readme.is_file(), f"Missing README.md for package: {readme}"
        assert len(readme.read_text(encoding="utf-8").strip()) > 100


def test_zero_corrupt_or_blank_files_in_packages() -> None:
    """Zero disk-recovery blank/null-filled files may reside anywhere inside packages/."""
    assert PACKAGES_DIR.is_dir()
    corrupt_files = []
    scanned = 0
    for item in _iter_clean_files(PACKAGES_DIR):
        scanned += 1
        if item.stat().st_size == 0:
            corrupt_files.append(str(item.relative_to(MONOREPO_ROOT)))
            continue
        with item.open("rb") as fh:
            head = fh.read(4096)
            if len(head.strip(b" \t\r\n\x00")) == 0 and len(fh.read().strip(b" \t\r\n\x00")) == 0:
                corrupt_files.append(str(item.relative_to(MONOREPO_ROOT)))
    assert scanned > 6000, f"Expected >6000 migrated clean files, scanned {scanned}"
    assert corrupt_files == [], f"Detected blank/corrupt files: {corrupt_files[:20]}"


def test_unified_registry_integrity_report() -> None:
    """validate_monorepo_integrity must return 100% valid metrics across all 6 packages."""
    registry = get_unified_registry()
    assert isinstance(registry, UnifiedAnimationRegistry)

    report = registry.validate_monorepo_integrity()
    assert isinstance(report, MonorepoIntegrityReport)
    assert report.is_valid is True, f"Integrity errors: {report.missing_paths}"
    assert report.total_subsystems == 6
    assert report.total_mcp_tools == 40
    assert report.total_procedural_generators == 83
    assert report.corrupt_files_detected == 0
    assert report.missing_paths == []
    assert all(report.subsystems_status.values())


@pytest.mark.parametrize(
    ("query", "expected_subsystem"),
    [
        ("viseme", "adobe-animation-mcp"),
        ("after effects", "after-effects-motion-engine"),
        ("dolly", "after-effects-motion-engine"),
        ("stick", "stykanimate-mcp"),
        ("pbr", "blender-procedural-lab"),
        ("ue5", "ianimation-3d"),
        ("hunyuan", "aoe-blender-mcp"),
        ("polyhaven", "aoe-blender-mcp"),
    ],
)
def test_cross_domain_tool_search(query: str, expected_subsystem: str) -> None:
    """Keyword queries must resolve matching tools/generators in the expected subsystem."""
    res = monorepo_inspect(action="search", query=query)
    assert isinstance(res, MonorepoToolSearchResult)
    assert res.total_matches >= 1, f"No tools matched query '{query}'"
    subsystem_ids = {item.subsystem_id for item in res.matches}
    assert expected_subsystem in subsystem_ids


def test_domain_filtered_search_and_lookup() -> None:
    """Filtering by domain returns strictly consolidated tools belonging to that domain."""
    registry = get_unified_registry()
    adobe_sub = registry.get_subsystem("adobe-animation-mcp")
    assert adobe_sub.domain == SubsystemDomain.ADOBE_2D_SUITE
    assert adobe_sub.tool_count == 8

    filtered = registry.search_tools(query="", domain="stick_2d_ik")
    assert len(filtered) == 6
    assert all(item.domain == SubsystemDomain.STICK_2D_IK for item in filtered)


def test_mcp_server_invocation_parity() -> None:
    """Verify consolidated single mcp_server contract (8 tools, unified_mcp_server alias identical)."""
    assert isinstance(mcp_server, FastMCPServer)
    assert unified_mcp_server is mcp_server
    assert len(mcp_server.list_tools()) == 8

    rep = mcp_server.call_tool("monorepo_inspect", action="subsystems", include_details=True)
    assert isinstance(rep, MonorepoIntegrityReport)
    assert rep.is_valid is True

    direct_rep = monorepo_inspect(action="subsystems")
    assert isinstance(direct_rep, MonorepoIntegrityReport)
    assert direct_rep.total_mcp_tools == rep.total_mcp_tools == 40

    search_res = mcp_server.call_tool("monorepo_inspect", action="search", query="viseme")
    assert isinstance(search_res, MonorepoToolSearchResult)
    assert search_res.total_matches >= 2


def test_ai_documentation_and_mcp_config_files() -> None:
    """All master AI docs, ingestion manifest, and mcp_servers.config.json must exist and parse cleanly."""
    required_files = [
        MONOREPO_ROOT / "AGENTS.md",
        MONOREPO_ROOT / "README.md",
        MONOREPO_ROOT / "PROJECT_STATUS.md",
        MONOREPO_ROOT / "mcp_servers.config.json",
        MONOREPO_ROOT / "docs" / "ARCHITECTURE.md",
        MONOREPO_ROOT / "docs" / "MCP_CATALOG.md",
        MONOREPO_ROOT / "docs" / "TOOL_IMPROVEMENTS_AUDIT.md",
        MONOREPO_ROOT / "docs" / "WORKFLOW_RECIPES.md",
        PACKAGES_DIR / "INGESTION_MANIFEST.json",
    ]
    for path in required_files:
        assert path.is_file(), f"Missing documentation/config file: {path}"
        assert len(path.read_text(encoding="utf-8").strip()) > 200

    mcp_cfg = json.loads((MONOREPO_ROOT / "mcp_servers.config.json").read_text(encoding="utf-8"))
    assert "mcpServers" in mcp_cfg
    assert set(mcp_cfg["mcpServers"].keys()) == {
        "ianimation-3d",
        "adobe-animation-mcp",
        "after-effects-motion-engine",
        "stykanimate-mcp",
        "aoe-blender-mcp",
    }

    manifest = json.loads((PACKAGES_DIR / "INGESTION_MANIFEST.json").read_text(encoding="utf-8"))
    assert manifest["total_valid_files_copied"] > 5000
    assert len(manifest["packages"]) == 6


def test_path_traversal_protection() -> None:
    """_confine_to_root must reject paths escaping the monorepo root."""
    with pytest.raises(ValueError, match="Path traversal rejected"):
        _confine_to_root(MONOREPO_ROOT, "../outside_secret.txt")
