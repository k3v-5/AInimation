"""Unified Monorepo Subsystem & Consolidated MCP Tool Registry for IANIMATION.

Provides strongly typed discovery, path-sanitized disk validation, tool search across
all 6 animation/render/VFX engines (**40 consolidated MCP tools** across 5 stdio servers
+ canonical Blender 5.2 procedural lab scripts), and unified MCP configuration export
(``mcp_servers.config.json``).

Complies 100% with GEMINI.md (SOLID, Zero-Any Policy, Pydantic v2 StrictBaseModel).
"""

from __future__ import annotations

from enum import StrEnum
import importlib.util
import inspect
import json
import os
from pathlib import Path
from typing import Dict, List, Literal, Optional, Set, Tuple, Union

from pydantic import Field

from backend.core.models import StrictBaseModel

DEFAULT_MONOREPO_ROOT = Path(__file__).resolve().parents[2]
MCPConfigPayload = Dict[str, Dict[str, Dict[str, Union[str, List[str]]]]]
IGNORED_SCAN_DIRS: Set[str] = {
    "__pycache__",
    ".pytest_cache",
    "node_modules",
    ".git",
    ".venv",
    "venv",
    "dist",
    "build",
    ".ruff_cache",
}


class SubsystemDomain(StrEnum):
    """Canonical animation/render domain identifiers across the monorepo."""

    AI_3D_ORCHESTRATOR = "ai_3d_orchestrator"
    ADOBE_2D_SUITE = "adobe_2d_suite"
    AFTER_EFFECTS_VFX = "after_effects_vfx"
    STICK_2D_IK = "stick_2d_ik"
    BLENDER_PROCEDURAL_LAB = "blender_procedural_lab"
    ASSET_ORCHESTRATION_ENGINE = "asset_orchestration_engine"


RuntimeKind = Literal["python", "node", "blender-python"]


class MCPToolSummary(StrictBaseModel):
    """Compact descriptor for a single consolidated MCP tool or gateway command."""

    name: str = Field(..., min_length=1)
    subsystem_id: str = Field(..., min_length=1)
    domain: SubsystemDomain
    category: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)


class SubsystemDescriptor(StrictBaseModel):
    """Complete architectural descriptor for one monorepo package."""

    id: str = Field(..., min_length=1)
    name: str = Field(..., min_length=1)
    domain: SubsystemDomain
    version: str = Field(..., min_length=1)
    runtime: RuntimeKind
    root_dir: str = Field(..., min_length=1)
    entrypoint: str = Field(..., min_length=1)
    readme_path: str = Field(..., min_length=1)
    command: str = Field(..., min_length=1)
    args: List[str] = Field(default_factory=list)
    tool_count: int = Field(..., ge=0)
    verified_files_count: int = Field(..., ge=0)
    capabilities: List[str] = Field(default_factory=list)
    tools: List[MCPToolSummary] = Field(default_factory=list)


class MonorepoIntegrityReport(StrictBaseModel):
    """Disk and schema validation report returned by ``validate_monorepo_integrity``."""

    is_valid: bool
    monorepo_root: str
    total_subsystems: int
    total_mcp_tools: int
    total_procedural_generators: int
    corrupt_files_detected: int
    subsystems_status: Dict[str, bool] = Field(default_factory=dict)
    missing_paths: List[str] = Field(default_factory=list)


class MonorepoToolSearchResult(StrictBaseModel):
    """Structured search response across the unified monorepo registry."""

    query: str
    domain_filter: Optional[str] = None
    total_matches: int
    matches: List[MCPToolSummary] = Field(default_factory=list)


class MCPToolDetail(StrictBaseModel):
    """Full introspection record for a single tool across the unified monorepo."""

    name: str = Field(..., min_length=1)
    subsystem_id: str = Field(..., min_length=1)
    subsystem_name: str = Field(..., min_length=1)
    domain: SubsystemDomain
    category: str = Field(..., min_length=1)
    description: str = Field(..., min_length=1)
    runtime: RuntimeKind
    entrypoint: str = Field(..., min_length=1)
    command: str = Field(..., min_length=1)
    args: List[str] = Field(default_factory=list)
    readme_path: str = Field(..., min_length=1)
    parameters: List[str] = Field(default_factory=list)
    required_parameters: List[str] = Field(default_factory=list)
    schema_source: str = Field(default="registry")


class RuntimeProbeStatus(StrictBaseModel):
    """Health status for a single local runtime or external bridge."""

    name: str
    available: bool
    detail: str
    path_or_endpoint: str = ""


class EnvironmentHealthReport(StrictBaseModel):
    """Comprehensive diagnostic report for all monorepo runtimes and bridges."""

    monorepo_valid: bool
    total_subsystems: int
    total_mcp_tools: int
    total_procedural_generators: int
    runtimes: List[RuntimeProbeStatus] = Field(default_factory=list)
    bridges: List[RuntimeProbeStatus] = Field(default_factory=list)


class BlenderGeneratorResult(StrictBaseModel):
    """Structured output returned by ``execute_blender_generator``."""

    status: str
    script_name: str
    script_path: str
    output_dir: str
    command: List[str] = Field(default_factory=list)
    syntax_valid: bool = True
    returncode: int = 0
    stdout_tail: str = ""
    stderr_tail: str = ""
    available_scripts: List[str] = Field(default_factory=list)


def _iter_clean_files(root_dir: Path) -> List[Path]:
    """Fast recursive file iterator pruning cache/build/dependency directories."""
    results: List[Path] = []
    if not root_dir.is_dir():
        return results
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in IGNORED_SCAN_DIRS]
        base = Path(dirpath)
        for fn in filenames:
            results.append(base / fn)
    return results


def _confine_to_root(root: Path, relative_path: str) -> Path:
    """Resolve ``relative_path`` and verify it stays strictly within ``root``."""
    resolved_root = root.resolve()
    candidate = (resolved_root / relative_path).resolve()
    try:
        candidate.relative_to(resolved_root)
    except ValueError as exc:
        raise ValueError(
            f"Path traversal rejected: '{relative_path}' escapes '{resolved_root}'"
        ) from exc
    return candidate


def _is_non_blank_file(path: Path) -> bool:
    """Return True if file exists and contains non-whitespace, non-null bytes."""
    if not path.is_file() or path.stat().st_size == 0:
        return False
    with path.open("rb") as fh:
        head = fh.read(4096)
        if len(head.strip(b" \t\r\n\x00")) > 0:
            return True
        return len(fh.read().strip(b" \t\r\n\x00")) > 0


def _build_tools(
    subsystem_id: str,
    domain: SubsystemDomain,
    grouped_specs: List[Tuple[str, List[Tuple[str, str]]]],
) -> List[MCPToolSummary]:
    """Build typed ``MCPToolSummary`` entries from compact category/tool pairs."""
    items: List[MCPToolSummary] = []
    for category, entries in grouped_specs:
        for tool_name, description in entries:
            items.append(
                MCPToolSummary(
                    name=tool_name,
                    subsystem_id=subsystem_id,
                    domain=domain,
                    category=category,
                    description=description,
                )
            )
    return items


def _ianimation_3d_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "ianimation-3d",
        SubsystemDomain.AI_3D_ORCHESTRATOR,
        [
            (
                "3d-pipeline",
                [
                    ("analyze_audio", "Extract musical BPM, rhythm onsets, stems, and beat timestamps from audio."),
                    ("image_to_3d", "Generate a 3D textured mesh (.glb/.obj) with PBR maps via selected AI or volumetric provider."),
                    ("auto_rig", "Bind an anatomical skeletal hierarchy (UE5 53-bone, Mixamo 21-bone, Avian, Canine) to a static 3D mesh."),
                    ("extract_mocap", "Extract 3D skeletal motion capture animation from reference video."),
                    ("build_scene", "Assemble a 3D scene with lighting and camera targeting Unreal Engine 5 ('ue5') or headless Blender 5.2 ('blender')."),
                    ("render_video", "Render final MP4 video or still via UE5 MRQ or headless Blender (--factory-startup)."),
                ],
            ),
            (
                "monorepo-gateway",
                [
                    ("execute_blender_generator", "List, dry-run validate, or run canonical procedural Blender scripts in packages/blender-procedural-lab/."),
                    ("monorepo_inspect", "Inspect monorepo health, 6-subsystem integrity, cross-engine tool search, or full tool schema details."),
                ],
            ),
        ],
    )


def _adobe_suite_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "adobe-animation-mcp",
        SubsystemDomain.ADOBE_2D_SUITE,
        [
            (
                "character-animator",
                [
                    ("adobe_puppet_build", "Build or enrich Character Animator .psd puppets (standard 14 visemes, multi-angle Head Turner, Walk rig, artwork slice, triggers/physics)."),
                    ("adobe_puppet_doctor", "Audit (0-100 rigging score), validate compliance, or auto-repair independence/physics tags on .psd/.ai puppets."),
                    ("adobe_puppet_session", "Bundle complete Character Animator recording takes (48kHz WAV, viseme JSON, trigger sheet, AE JSX) or launch Character Animator."),
                ],
            ),
            (
                "illustrator-vector",
                [
                    ("adobe_illustrator", "Automate Adobe Illustrator vector workflows: create artboards, vectorize sketches, auto-rig slice, harmonize palettes, export .ai/.svg, or run JSX."),
                ],
            ),
            (
                "neural-audio-lipsync",
                [
                    ("adobe_voice_lipsync", "Synthesize 48kHz standard/expressive neural speech WAV, calculate phoneme/viseme cues, export lip-sync markers (.jsx/.json/.csv), or list voices."),
                ],
            ),
            (
                "after-effects-25d",
                [
                    ("adobe_25d_stage", "Stage 2D puppets in After Effects 2.5D parallax compositions: manifests, 3D camera rigs, bounce expressions, puppet import, and aerender jobs."),
                ],
            ),
            (
                "autonomous-pipelines",
                [
                    ("adobe_pipeline_produce", "One-click 2D production pipelines: complete talking character (PSD + 48kHz WAV + lip-sync) or 9:16/16:9 social clip package."),
                    ("adobe_diagnostics", "Inspect installed Adobe suite environment, query roadmap status, or encode preview frames as Base64 PNG/JPEG."),
                ],
            ),
        ],
    )


def _motion_vfx_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "after-effects-motion-engine",
        SubsystemDomain.AFTER_EFFECTS_VFX,
        [
            (
                "project-and-orchestration",
                [
                    ("ae_project", "Manage persistent versioned After Effects IR projects: create, open, save, close, status, list_revisions, diff, restore, validate, or cancel."),
                    ("ae_video_orchestrate", "Orchestrate canonical IR video from script, apply viral kinetic caption presets, inspect preview frames, or export After Effects .jsx."),
                    ("ae_live_bridge", "Control live Adobe After Effects bridge: run scripts, get results, create compositions, apply effects, list .ffx presets, or set audio levels."),
                ],
            ),
            (
                "social-and-vlog",
                [
                    ("ae_social_clips", "Transcribe local audio phonetically, score top viral 30-60s clips, compute 16:9-to-9:16 dynamic auto-reframe, or package high-CTR releases."),
                    ("ae_vlog_pipeline", "Execute 22-phase multi-lingual vlog pipeline: classify footage, match B-Roll, generate silence jump-cut plans, produce AE JSX, or check status."),
                ],
            ),
            (
                "editorial-and-compositing",
                [
                    ("ae_dataviz", "Parse CSV/JSON datasets, compile animated After Effects DataViz specifications, and transpile DataViz IR AST into executable .jsx."),
                    ("ae_editorial_qa", "Run Editorial Document v4 QA audits, compare semantic revisions, generate smart trim/best-take plans, or detect dialogue redundancy."),
                    ("ae_compositing", "Detect subject contours, assemble 3-layer text-behind-subject depth sandwiches, or composite multi-take single-plate clones."),
                ],
            ),
            (
                "vfx-compilers",
                [
                    ("ae_vfx_optics_temporal", "Compile optical camera & temporal VFX: snap zooms, vintage fisheye, Vertigo dolly zoom, posterize time, beat-synced C^1 speed ramps, and temporal plans."),
                    ("ae_vfx_film_rhythm_type", "Apply Kodak 16mm/35mm grain/halation & auteur grading, flash cuts & blackout vacuum drops, and brutalist TIME-style / liquid chrome kinetic typography."),
                    ("ae_vfx_camera_photonics", "Compile Snorricam body lock, infinite zoom portals, 360-deg gyro rolls, whip-pans, shutter drag echo, anamorphic streak flares, and FLIR thermal vision."),
                    ("ae_vfx_mixed_kinetics", "Compile manga impact frames, procedural anime speed lines, 35mm sprocket holes, 808 sub-bass bounce physics, aspect-ratio breathing, and Y2K datamosh."),
                ],
            ),
        ],
    )


def _stick_animator_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "stykanimate-mcp",
        SubsystemDomain.STICK_2D_IK,
        [
            (
                "capabilities",
                [
                    ("styk_capabilities", "Report supported formats (.styk, .stkz, .stykmov, .piv, .stk), Python Pivot codec status, and currently open projects."),
                ],
            ),
            (
                "project-and-figures",
                [
                    ("styk_project", "Manage stick-figure project lifecycle: open, close, describe, validate, save, list timeline ticks, or seek playhead."),
                    ("styk_figure", "List, describe joint hierarchies, instantiate, duplicate, delete, or transform stick-figure instances across keyframes."),
                ],
            ),
            (
                "pose-layers-timeline",
                [
                    ("styk_pose", "Evaluate solved FK/IK joint coordinates, set joint angles/root poses, move IK end-effectors, configure IK pins/chains, or reset pose."),
                    ("styk_layer_style", "List/create/rename/reorder/delete z-ordered layers and update figure/segment colors, opacity, and stroke thickness."),
                    ("styk_timeline", "Edit keyframes (add/delete/duplicate/reorder), adjust tick timing/FPS/canvas dimensions, and undo/redo edits."),
                ],
            ),
        ],
    )


def _aoe_blender_mcp_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "aoe-blender-mcp",
        SubsystemDomain.ASSET_ORCHESTRATION_ENGINE,
        [
            (
                "blender-live-and-ai",
                [
                    ("blender_live", "Control live Blender TCP bridge (:9876): bridge_health, scene_info, object_info, execute_code, viewport_screenshot, or set_texture."),
                    ("blender_ai_3d_gen", "Generate, poll, and import AI 3D meshes via Tencent Hunyuan3D or Hyper3D Rodin (includes atomic generate_and_import with auto-polling)."),
                    ("blender_asset_library", "Search, preview, and download-import CC0 HDRIs, PBR textures, and 3D models into Blender from PolyHaven or Sketchfab."),
                ],
            ),
            (
                "uaf-headless-worldgen",
                [
                    ("aoe_generate_terrain", "Generate deterministic offline UAF macro-landscape heightfield with hydraulic/thermal erosion, .r8 climate weightmaps, and UE5 .r16 heightmap."),
                    ("aoe_generate_wfc_level", "Solve a deterministic offline 2D Wave Function Collapse Sci-Fi interior level grid and export a UE5 level manifest JSON."),
                    ("aoe_inspect_modules", "Inspect available Core AOE (Phases F1-F80) and Universal Asset Factory (UAF-81.0..81.92) Python modules."),
                ],
            ),
        ],
    )


def _blender_lab_tools() -> List[MCPToolSummary]:
    return _build_tools(
        "blender-procedural-lab",
        SubsystemDomain.BLENDER_PROCEDURAL_LAB,
        [
            (
                "procedural-generators",
                [
                    ("blender_characters_and_rigs", "Canonical procedural 3D characters, chunk-proportioned rigs, survivors, and test dummies in Blender 5.2."),
                    ("blender_animations_and_ik", "Official combat/locomotion cycles, bimanual weapon grip IK solvers, and bone diagnostics in Blender 5.2."),
                    ("blender_pbr_textures_and_benches", "Shader Balls Material Test Bench V5, 2K ORM/Normal PBR synthesis, industrial trim sheets, and HUD textures."),
                    ("blender_modular_kits_and_props", "Modular 90-asset architectural kits, 50 props, 30 hazards, 3D bestiary, and 20 tactical weapons."),
                    ("blender_ue5_fbx_exporters", "Batch FBX exporters calibrated for Unreal Engine 5 skeletal and static mesh pipelines."),
                ],
            ),
        ],
    )


class UnifiedAnimationRegistry:
    """Central discovery and validation gateway across all 6 unified animation subsystems."""

    def __init__(self, monorepo_root: Optional[Path] = None) -> None:
        self.root: Path = (monorepo_root or DEFAULT_MONOREPO_ROOT).resolve()
        self._subsystems: Dict[str, SubsystemDescriptor] = {}
        self._build_registry()

    def _count_verified_files(self, rel_dir: str) -> int:
        target = _confine_to_root(self.root, rel_dir)
        if not target.exists():
            return 0
        return sum(1 for p in _iter_clean_files(target) if p.stat().st_size > 0)

    def _build_registry(self) -> None:
        defs: List[SubsystemDescriptor] = [
            SubsystemDescriptor(
                id="ianimation-3d",
                name="IANIMATION 3D AI Orchestrator",
                domain=SubsystemDomain.AI_3D_ORCHESTRATOR,
                version="2.0.0",
                runtime="python",
                root_dir="packages/3d-ai-engine",
                entrypoint="backend/mcp/server.py",
                readme_path="packages/3d-ai-engine/README.md",
                command="python",
                args=["-m", "backend.main"],
                tool_count=len(_ianimation_3d_tools()),
                verified_files_count=self._count_verified_files("backend"),
                capabilities=[
                    "image-to-3d-volumetric",
                    "quad-remeshing",
                    "pbr-baking",
                    "se3-rigid-articulation",
                    "two-bone-ik",
                    "blender-headless",
                    "unreal-engine-5-remote-control",
                    "tauri-3d-viewport",
                ],
                tools=_ianimation_3d_tools(),
            ),
            SubsystemDescriptor(
                id="adobe-animation-mcp",
                name="Adobe Animation Suite & Character Animator MCP",
                domain=SubsystemDomain.ADOBE_2D_SUITE,
                version="5.0.0",
                runtime="node",
                root_dir="packages/adobe-suite",
                entrypoint="packages/adobe-suite/src/index.ts",
                readme_path="packages/adobe-suite/README.md",
                command="npx",
                args=["tsx", "packages/adobe-suite/src/index.ts"],
                tool_count=len(_adobe_suite_tools()),
                verified_files_count=self._count_verified_files("packages/adobe-suite"),
                capabilities=[
                    "character-animator-psd-rigging",
                    "14-mouth-visemes",
                    "head-turner-multi-angle",
                    "illustrator-vector-slicing",
                    "neural-tts-48khz-lipsync",
                    "after-effects-25d-stage",
                ],
                tools=_adobe_suite_tools(),
            ),
            SubsystemDescriptor(
                id="after-effects-motion-engine",
                name="After Effects Motion Graphics & VFX Engine",
                domain=SubsystemDomain.AFTER_EFFECTS_VFX,
                version="2.0.0",
                runtime="node",
                root_dir="packages/motion-vfx",
                entrypoint="packages/motion-vfx/src/index.ts",
                readme_path="packages/motion-vfx/README.md",
                command="npx",
                args=["tsx", "packages/motion-vfx/src/index.ts"],
                tool_count=len(_motion_vfx_tools()),
                verified_files_count=self._count_verified_files("packages/motion-vfx"),
                capabilities=[
                    "after-effects-extendscript-ir",
                    "kinetic-typography-brutalist",
                    "beat-sync-speed-ramps",
                    "kodak-film-emulation",
                    "snorricam-and-dolly-zoom",
                    "anamorphic-and-flir-photonics",
                    "autonomous-vlog-and-dataviz",
                    "editorial-qa-validation",
                ],
                tools=_motion_vfx_tools(),
            ),
            SubsystemDescriptor(
                id="stykanimate-mcp",
                name="StykAnimate 2D Stick-Figure IK Engine",
                domain=SubsystemDomain.STICK_2D_IK,
                version="2.0.0",
                runtime="node",
                root_dir="packages/stick-animator",
                entrypoint="packages/stick-animator/stykanimate-mcp/src/index.js",
                readme_path="packages/stick-animator/README.md",
                command="node",
                args=["packages/stick-animator/stykanimate-mcp/src/index.js"],
                tool_count=len(_stick_animator_tools()),
                verified_files_count=self._count_verified_files("packages/stick-animator"),
                capabilities=[
                    "2d-stick-figure-ik",
                    "styk-stkz-stykmov-codec",
                    "pivot-piv-stk-bridge",
                    "headless-pose-solver",
                    "html5-and-mp4-export",
                ],
                tools=_stick_animator_tools(),
            ),
            SubsystemDescriptor(
                id="blender-procedural-lab",
                name="Blender 5.2 Procedural 3D & PBR Texture Lab",
                domain=SubsystemDomain.BLENDER_PROCEDURAL_LAB,
                version="2.0.0",
                runtime="blender-python",
                root_dir="packages/blender-procedural-lab",
                entrypoint="packages/blender-procedural-lab/run_generator.py",
                readme_path="packages/blender-procedural-lab/README.md",
                command="python",
                args=["packages/blender-procedural-lab/run_generator.py"],
                tool_count=len(_blender_lab_tools()),
                verified_files_count=self._count_verified_files("packages/blender-procedural-lab"),
                capabilities=[
                    "shader-balls-material-test-bench",
                    "2k-pbr-orm-normal-synthesis",
                    "modular-kits-90-assets",
                    "3d-bestiary-and-arsenal",
                    "bimanual-ik-solvers",
                    "ue5-fbx-batch-export",
                ],
                tools=_blender_lab_tools(),
            ),
            SubsystemDescriptor(
                id="aoe-blender-mcp",
                name="Asset Orchestration Engine (AOE) & Universal Asset Factory",
                domain=SubsystemDomain.ASSET_ORCHESTRATION_ENGINE,
                version="2.0.0",
                runtime="python",
                root_dir="packages/asset-orchestration-engine",
                entrypoint="packages/asset-orchestration-engine/mcp/server.py",
                readme_path="packages/asset-orchestration-engine/README.md",
                command="python",
                args=["packages/asset-orchestration-engine/mcp/server.py"],
                tool_count=len(_aoe_blender_mcp_tools()),
                verified_files_count=self._count_verified_files("packages/asset-orchestration-engine"),
                capabilities=[
                    "deterministic-intent-compiler-f1-f80",
                    "universal-asset-factory-uaf",
                    "wfc-2d-3d-procedural-levels",
                    "macro-landscape-hydraulic-erosion-r16",
                    "goap-multi-agent-npc-ai",
                    "hunyuan3d-and-hyper3d-rodin",
                    "polyhaven-and-sketchfab-bridge",
                    "ue5-portable-asset-bundling",
                    "mcp-jsonrpc-stdio-server",
                ],
                tools=_aoe_blender_mcp_tools(),
            ),
        ]
        self._subsystems = {item.id: item for item in defs}

    def list_subsystems(self) -> List[SubsystemDescriptor]:
        """Return descriptors for all registered monorepo subsystems."""
        return list(self._subsystems.values())

    def get_subsystem(self, subsystem_id: str) -> SubsystemDescriptor:
        """Retrieve a subsystem descriptor by ID or raise KeyError."""
        if subsystem_id not in self._subsystems:
            raise KeyError(f"Unknown subsystem '{subsystem_id}'. Available: {list(self._subsystems.keys())}")
        return self._subsystems[subsystem_id]

    def count_procedural_generators(self) -> int:
        """Count canonical active Python generator/exporter scripts inside blender-procedural-lab (excluding archive/)."""
        lab_root = _confine_to_root(self.root, "packages/blender-procedural-lab")
        count = 0
        for sub in ("generators", "exporters"):
            sub_dir = lab_root / sub
            if sub_dir.exists():
                count += sum(1 for p in sub_dir.rglob("*.py") if _is_non_blank_file(p))
        return count

    def search_tools(self, query: str, domain: Optional[str] = None) -> List[MCPToolSummary]:
        """Search registered consolidated tools case-insensitively across subsystems."""
        q = query.strip().lower()
        dom_filter = domain.strip().lower() if domain else None
        results: List[MCPToolSummary] = []

        for subsystem in self._subsystems.values():
            if dom_filter and subsystem.domain.value != dom_filter and subsystem.id != dom_filter:
                continue
            for tool in subsystem.tools:
                if not q:
                    results.append(tool)
                    continue
                haystack = f"{tool.name} {tool.category} {tool.description} {tool.subsystem_id}".lower()
                cap_match = any(q in cap.lower() for cap in subsystem.capabilities)
                if q in haystack or cap_match:
                    results.append(tool)
        return results

    def _load_aoe_tool_schema(self, tool_name: str) -> Tuple[List[str], List[str], str]:
        """Introspect live parameter list for a consolidated AOE tool from mcp/server.py."""
        aoe_srv_path = _confine_to_root(self.root, "packages/asset-orchestration-engine/mcp/server.py")
        if not aoe_srv_path.is_file():
            return [], [], "registry"
        spec = importlib.util.spec_from_file_location("_aoe_mcp_server_introspect", aoe_srv_path)
        if spec is None or spec.loader is None:
            return [], [], "registry"
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        tools_list = getattr(mod, "CONSOLIDATED_AOE_TOOLS", [])
        for entry in tools_list:
            if isinstance(entry, dict) and str(entry.get("name", "")).lower() == tool_name.lower():
                inp = entry.get("inputSchema", {})
                if isinstance(inp, dict):
                    props = inp.get("properties", {})
                    reqs = inp.get("required", [])
                    return (
                        list(props.keys()) if isinstance(props, dict) else [],
                        [str(r) for r in reqs] if isinstance(reqs, list) else [],
                        "aoe-consolidated-mcp",
                    )
        return [], [], "registry"

    def get_tool_detail(self, tool_name: str) -> MCPToolDetail:
        """Return enriched metadata and parameter introspection for any registered consolidated tool."""
        q = tool_name.strip().lower()
        if not q:
            raise ValueError("tool_name must be a non-empty string.")

        for sub in self._subsystems.values():
            for tool in sub.tools:
                if tool.name.lower() == q:
                    params: List[str] = []
                    required: List[str] = []
                    schema_source = "registry"

                    if sub.id == "ianimation-3d":
                        from backend.mcp import tools as mcp_tools_mod

                        fn = getattr(mcp_tools_mod, tool.name, None)
                        if callable(fn):
                            sig = inspect.signature(fn)
                            for pname, pval in sig.parameters.items():
                                params.append(pname)
                                if pval.default is inspect.Parameter.empty:
                                    required.append(pname)
                            schema_source = "python-inspect"
                    elif sub.id == "aoe-blender-mcp":
                        params, required, schema_source = self._load_aoe_tool_schema(tool.name)

                    return MCPToolDetail(
                        name=tool.name,
                        subsystem_id=sub.id,
                        subsystem_name=sub.name,
                        domain=sub.domain,
                        category=tool.category,
                        description=tool.description,
                        runtime=sub.runtime,
                        entrypoint=sub.entrypoint,
                        command=sub.command,
                        args=list(sub.args),
                        readme_path=sub.readme_path,
                        parameters=params,
                        required_parameters=required,
                        schema_source=schema_source,
                    )

        raise KeyError(f"Tool '{tool_name}' not found in UnifiedAnimationRegistry.")

    def validate_monorepo_integrity(self) -> MonorepoIntegrityReport:
        """Verify all 6 packages exist on disk, entrypoints exist, and 0 blank/corrupt files reside in packages/."""
        missing_paths: List[str] = []
        subsystems_status: Dict[str, bool] = {}

        for sub in self._subsystems.values():
            ok = True
            for rel in (sub.root_dir, sub.entrypoint, sub.readme_path):
                resolved = _confine_to_root(self.root, rel)
                if not resolved.exists():
                    missing_paths.append(rel)
                    ok = False
                elif resolved.is_file() and not _is_non_blank_file(resolved):
                    missing_paths.append(f"{rel} (corrupt/blank)")
                    ok = False
            subsystems_status[sub.id] = ok

        packages_root = _confine_to_root(self.root, "packages")
        corrupt_files_detected = 0
        if packages_root.exists():
            for p in _iter_clean_files(packages_root):
                if not _is_non_blank_file(p):
                    corrupt_files_detected += 1

        total_mcp_tools = sum(
            s.tool_count for s in self._subsystems.values() if s.domain != SubsystemDomain.BLENDER_PROCEDURAL_LAB
        )
        total_generators = self.count_procedural_generators()
        is_valid = (
            all(subsystems_status.values())
            and len(missing_paths) == 0
            and corrupt_files_detected == 0
            and len(self._subsystems) == 6
        )

        return MonorepoIntegrityReport(
            is_valid=is_valid,
            monorepo_root=str(self.root),
            total_subsystems=len(self._subsystems),
            total_mcp_tools=total_mcp_tools,
            total_procedural_generators=total_generators,
            corrupt_files_detected=corrupt_files_detected,
            subsystems_status=subsystems_status,
            missing_paths=missing_paths,
        )

    def build_mcp_config(self) -> MCPConfigPayload:
        """Build standard ``mcpServers`` dictionary ready for Claude/Cursor/Antigravity."""
        servers: Dict[str, Dict[str, Union[str, List[str]]]] = {}
        for sub in self._subsystems.values():
            if sub.domain == SubsystemDomain.BLENDER_PROCEDURAL_LAB:
                continue
            servers[sub.id] = {
                "command": sub.command,
                "args": list(sub.args),
                "cwd": str(_confine_to_root(self.root, ".")),
            }
        return {"mcpServers": servers}

    def export_mcp_config(
        self,
        output_path: Optional[Path] = None,
    ) -> MCPConfigPayload:
        """Write ``mcp_servers.config.json`` confined to monorepo root."""
        config = self.build_mcp_config()
        target = output_path or (self.root / "mcp_servers.config.json")
        if target.is_absolute():
            rel_str = str(target.resolve().relative_to(self.root))
        else:
            rel_str = str(target)
        resolved_target = _confine_to_root(self.root, rel_str)
        resolved_target.write_text(json.dumps(config, indent=2) + "\n", encoding="utf-8")
        return config


_default_registry: Optional[UnifiedAnimationRegistry] = None


def get_unified_registry() -> UnifiedAnimationRegistry:
    """Return process-wide singleton ``UnifiedAnimationRegistry`` instance."""
    global _default_registry
    if _default_registry is None:
        _default_registry = UnifiedAnimationRegistry()
    return _default_registry
