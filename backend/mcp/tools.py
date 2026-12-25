"""
Consolidated FastMCP Tool Implementations for IANIMATION.

Exposes the 8 consolidated 3D/UE5/Blender production & monorepo gateway tools
with 100% strict typing, boundary validation, telemetry emission, and dual invocation
parity (Python + MCP JSON-RPC 2.0).
"""

from __future__ import annotations

import logging
from pathlib import Path
import re
import shutil
import socket
import subprocess
import sys
from typing import Dict, List, Literal, Optional, Union

from backend.ai.audio import analyze_audio as ai_analyze_audio
from backend.ai.auto_rig import auto_rig as ai_auto_rig
from backend.ai.image_to_3d import (
    FalAIProvider,
    Hunyuan3DProvider,
    TrellisProvider,
    TripoProvider,
    VolumetricReliefProvider,
    generate_procedural_glb,
)
from backend.ai.mocap import extract_mocap as ai_extract_mocap
from backend.blender.adapter import BlenderAdapter
from backend.core.models import (
    AudioAnalysisResult,
    AutoRigResult,
    ImageTo3DResult,
    LogEvent,
    MocapResult,
    ProgressEvent,
    RenderResult,
    SceneBuildResult,
    SceneConfig,
)
from backend.core.telemetry import get_telemetry_bus
from backend.engines.base import get_engine_adapter
from backend.mcp.unified_registry import (
    BlenderGeneratorResult,
    EnvironmentHealthReport,
    MCPToolDetail,
    MonorepoIntegrityReport,
    MonorepoToolSearchResult,
    RuntimeProbeStatus,
    _confine_to_root,
    get_unified_registry,
)

logger = logging.getLogger("ianimation.mcp.tools")

_RESOLUTION_RE = re.compile(r"^\d{2,5}x\d{2,5}$")

SceneConfigValue = Union[
    str,
    int,
    float,
    bool,
    None,
    List[Dict[str, float]],
    Dict[str, Union[str, float, bool]],
]
SceneConfigDict = Dict[str, SceneConfigValue]


def _validate_non_empty_str(value: object, param_name: str) -> str:
    """Validate required non-empty string arguments without embedded null bytes."""
    if not isinstance(value, str) or not value.strip():
        raise TypeError(f"{param_name} must be a non-empty string, got {type(value).__name__}")
    if "\x00" in value:
        raise ValueError(f"{param_name} must not contain null bytes.")
    return value.strip()


def _validate_resolution(resolution: str) -> str:
    """Validate resolution string matches WxH within sensible bounds."""
    cleaned = _validate_non_empty_str(resolution, "resolution").lower()
    if not _RESOLUTION_RE.match(cleaned):
        raise ValueError(f"resolution must match 'WxH' (e.g. '1920x1080'), got '{resolution}'")
    w_str, h_str = cleaned.split("x", 1)
    w, h = int(w_str), int(h_str)
    if not (64 <= w <= 8192 and 64 <= h <= 8192):
        raise ValueError(f"resolution dimensions must be within 64..8192 px, got {w}x{h}")
    return cleaned


def analyze_audio(
    audio_path: str,
    separate_stems: bool = True,
    tempo_hint: Optional[float] = None,
) -> AudioAnalysisResult:
    """
    Extract musical BPM, rhythm onsets, and beat timestamps from an audio track.

    Args:
        audio_path: Path to the audio file (.wav, .mp3, .ogg, .flac).
        separate_stems: Whether to perform 4-stem track separation.
        tempo_hint: Optional BPM prior hint (30.0..300.0).

    Returns:
        AudioAnalysisResult containing BPM and beat grid.
    """
    clean_path = _validate_non_empty_str(audio_path, "audio_path")
    if tempo_hint is not None and not (30.0 <= float(tempo_hint) <= 300.0):
        raise ValueError(f"tempo_hint must be between 30.0 and 300.0 BPM, got {tempo_hint}")

    bus = get_telemetry_bus()
    bus.emit_threadsafe(
        ProgressEvent(
            stage="audio_analysis",
            percentage=20.0,
            message=f"Analyzing audio file '{clean_path}'",
        )
    )
    result = ai_analyze_audio(audio_path=clean_path, separate_stems=separate_stems, tempo_hint=tempo_hint)
    bus.emit_threadsafe(
        ProgressEvent(
            stage="audio_analysis",
            percentage=100.0,
            message=f"Audio analysis complete: {result.bpm} BPM",
        )
    )
    return result


def image_to_3d(
    image_path: str,
    provider: str = "auto",
    texture_resolution: int = 1024,
    output_path: Optional[str] = None,
) -> ImageTo3DResult:
    """
    Generate a 3D textured mesh (.glb/.obj) with PBR maps from a 2D reference image.

    Routes cleanly to volumetric relief or neural 3D provider adapters (Tripo, Fal.ai,
    Hunyuan3D-2, TRELLIS) with telemetry reporting and deterministic offline fallback.

    Args:
        image_path: Path to the concept image file (.png, .jpg, .webp).
        provider: Provider ID ('auto', 'procedural_cpu', 'volumetric_relief', 'tripo_ai', 'fal_ai', 'hunyuan3d_2', 'trellis').
        texture_resolution: PBR texture resolution in pixels (256..4096).
        output_path: Optional destination path for the output .glb/.obj mesh.

    Returns:
        ImageTo3DResult with mesh path, textures, and vertex statistics.
    """
    clean_img = _validate_non_empty_str(image_path, "image_path")
    if not (256 <= int(texture_resolution) <= 4096):
        raise ValueError(f"texture_resolution must be between 256 and 4096, got {texture_resolution}")

    prov = provider.strip().lower()
    dest = output_path or str(Path(clean_img).with_suffix(".obj" if prov == "volumetric_relief" else ".glb"))
    if "\x00" in dest:
        raise ValueError("output_path must not contain null bytes.")

    bus = get_telemetry_bus()
    bus.emit_threadsafe(
        ProgressEvent(
            stage="image_to_3d",
            percentage=15.0,
            message=f"Synthesizing 3D mesh from '{clean_img}' via provider='{prov}'",
        )
    )

    result: Optional[ImageTo3DResult] = None
    if prov == "volumetric_relief":
        result = VolumetricReliefProvider().generate(clean_img, dest)
    elif prov in ("tripo", "tripo_ai", "fal", "fal_ai", "hunyuan", "hunyuan3d_2", "trellis"):
        provider_map = {
            "tripo": TripoProvider,
            "tripo_ai": TripoProvider,
            "fal": FalAIProvider,
            "fal_ai": FalAIProvider,
            "hunyuan": Hunyuan3DProvider,
            "hunyuan3d_2": Hunyuan3DProvider,
            "trellis": TrellisProvider,
        }
        try:
            result = provider_map[prov]().generate(clean_img, dest)
        except Exception as exc:
            warn_msg = f"Neural provider '{prov}' unavailable ({exc}); falling back to procedural_cpu GLB."
            logger.warning(warn_msg)
            bus.emit_threadsafe(LogEvent(level="WARNING", source="image_to_3d", message=warn_msg))

    if result is None:
        result = generate_procedural_glb(
            image_path=clean_img,
            output_path=dest,
            provider_name=provider,
            texture_resolution=texture_resolution,
        )

    bus.emit_threadsafe(
        ProgressEvent(
            stage="image_to_3d",
            percentage=100.0,
            message=f"3D mesh ready: {result.mesh_path} ({result.vertex_count} verts)",
        )
    )
    return result


def auto_rig(
    mesh_path: str,
    skeleton_type: str = "ue5_mannequin",
    output_path: Optional[str] = None,
    engine: str = "auto",
) -> AutoRigResult:
    """
    Bind an anatomical skeletal hierarchy (UE5 Mannequin, Mixamo, Avian, Canine) to a static 3D mesh.

    Args:
        mesh_path: Path to input 3D mesh (.glb/.obj/.fbx).
        skeleton_type: Hierarchy standard ('ue5_mannequin', 'mixamo', 'avian', 'canine').
        output_path: Optional destination for the rigged character asset.
        engine: Target rigging engine ('auto', 'ue5', or 'blender').

    Returns:
        AutoRigResult with bone hierarchy and binding status.
    """
    clean_mesh = _validate_non_empty_str(mesh_path, "mesh_path")
    if output_path is not None and "\x00" in output_path:
        raise ValueError("output_path must not contain null bytes.")

    return ai_auto_rig(
        mesh_path=clean_mesh,
        skeleton_type=skeleton_type,
        output_path=output_path,
        engine=engine,
    )


def extract_mocap(
    video_path: str,
    target_fps: int = 30,
    output_path: Optional[str] = None,
) -> MocapResult:
    """
    Extract 3D skeletal motion capture animation from reference video.

    Args:
        video_path: Path to dance or motion video (.mp4, .mov).
        target_fps: Target frame rate for animation keys (1..240).
        output_path: Optional output path for the animation track (.glb).

    Returns:
        MocapResult with animation path and frame count.
    """
    clean_vid = _validate_non_empty_str(video_path, "video_path")
    if not (1 <= int(target_fps) <= 240):
        raise ValueError(f"target_fps must be between 1 and 240, got {target_fps}")
    if output_path is not None and "\x00" in output_path:
        raise ValueError("output_path must not contain null bytes.")

    return ai_extract_mocap(video_path=clean_vid, target_fps=target_fps, output_path=output_path)


def build_scene(
    scene_config: Union[SceneConfig, SceneConfigDict],
    engine: Literal["ue5", "blender"] = "ue5",
) -> SceneBuildResult:
    """
    Assemble a 3D scene (Unreal Engine 5 Level Sequence or headless Blender .blend) with lighting and camera.

    Args:
        scene_config: Specification of mesh, animation, lighting, and camera keyframes.
        engine: Target engine adapter ('ue5' or 'blender'). Defaults to 'ue5'.

    Returns:
        SceneBuildResult with instantiated sequence/scene path and actor IDs.
    """
    if isinstance(scene_config, dict):
        config_obj = SceneConfig.model_validate(scene_config)
    else:
        config_obj = scene_config

    adapter = get_engine_adapter(engine)
    return adapter.build_scene(config_obj)


def build_ue5_scene(scene_config: Union[SceneConfig, SceneConfigDict]) -> SceneBuildResult:
    """
    Assemble an Unreal Engine 5 cinematic scene (Level Sequence) with lighting and camera.
    High-fidelity alias for ``build_scene(scene_config, engine='ue5')``.
    """
    return build_scene(scene_config, engine="ue5")


def render_video(
    scene_path: str,
    output_path: str,
    fps: int = 60,
    resolution: str = "1920x1080",
    warmup_frames: int = 15,
    anti_aliasing_samples: int = 8,
    engine: Literal["auto", "ue5", "blender"] = "auto",
) -> RenderResult:
    """
    Render final cinematic video or still from Level Sequence (UE5 MRQ) or Blender scene.

    Args:
        scene_path: Path to Level Sequence package or Blender .blend/.glb/.obj file.
        output_path: Destination path for final .mp4 video or PNG/JPG image.
        fps: Video frame rate (1..240).
        resolution: Output resolution string (e.g. '1280x720', '1920x1080').
        warmup_frames: Simulation warmup frames (0..300).
        anti_aliasing_samples: Spatial/temporal AA samples (1..128).
        engine: Target engine ('auto', 'ue5', or 'blender').

    Returns:
        RenderResult with final video file statistics.
    """
    clean_scene = _validate_non_empty_str(scene_path, "scene_path")
    clean_output = _validate_non_empty_str(output_path, "output_path")
    clean_res = _validate_resolution(resolution)
    if not (1 <= int(fps) <= 240):
        raise ValueError(f"fps must be between 1 and 240, got {fps}")
    if not (0 <= int(warmup_frames) <= 300):
        raise ValueError(f"warmup_frames must be between 0 and 300, got {warmup_frames}")
    if not (1 <= int(anti_aliasing_samples) <= 128):
        raise ValueError(f"anti_aliasing_samples must be between 1 and 128, got {anti_aliasing_samples}")

    eng = engine.lower().strip()
    if eng == "auto":
        if clean_scene.endswith((".blend", ".obj", ".glb", ".gltf")) or clean_output.endswith((".png", ".jpg")):
            eng = "blender"
        else:
            eng = "ue5"

    adapter = get_engine_adapter(eng)
    return adapter.render_video(
        scene_path=clean_scene,
        output_path=clean_output,
        fps=fps,
        resolution=clean_res,
        warmup_frames=warmup_frames,
        anti_aliasing_samples=anti_aliasing_samples,
    )


def list_monorepo_subsystems(include_details: bool = True) -> MonorepoIntegrityReport:
    """
    List all 6 unified animation/render/VFX monorepo subsystems and validate disk integrity.

    Args:
        include_details: When True (default), verifies per-package entrypoints and zero corrupt files.

    Returns:
        MonorepoIntegrityReport with tool counts, procedural generator counts, and package status.
    """
    _ = include_details
    registry = get_unified_registry()
    return registry.validate_monorepo_integrity()


def search_monorepo_tools(
    query: str = "",
    domain: Optional[str] = None,
) -> MonorepoToolSearchResult:
    """
    Search MCP tools and procedural Blender generators across all 6 monorepo engines.

    Args:
        query: Keyword or capability substring to search for (empty lists all registered tools).
        domain: Optional domain identifier or subsystem ID filter.

    Returns:
        MonorepoToolSearchResult containing typed matches across unified packages.
    """
    if not isinstance(query, str):
        raise TypeError(f"query must be a string, got {type(query).__name__}")
    registry = get_unified_registry()
    matches = registry.search_tools(query=query, domain=domain)
    return MonorepoToolSearchResult(
        query=query,
        domain_filter=domain,
        total_matches=len(matches),
        matches=matches,
    )


def describe_monorepo_tool(tool_name: str) -> MCPToolDetail:
    """
    Retrieve full schema, parameter names, subsystem routing, and runtime details for any monorepo tool.

    Args:
        tool_name: Exact name of any registered tool across the 6 unified engines.

    Returns:
        MCPToolDetail with entrypoint, command, runtime, parameters, and description.
    """
    clean_name = _validate_non_empty_str(tool_name, "tool_name")
    registry = get_unified_registry()
    return registry.get_tool_detail(clean_name)


def _probe_tcp_port(host: str, port: int, timeout: float = 0.4) -> bool:
    """Non-blocking TCP reachability probe for local engine bridges."""
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def check_environment_health() -> EnvironmentHealthReport:
    """
    Probe all local runtimes (Python, Node.js, Blender 5.2 LTS, FFmpeg), live bridges
    (UE5 Remote Control :30010, Blender MCP Addon :9876), and monorepo integrity.

    Returns:
        EnvironmentHealthReport summarizing readiness of every subsystem.
    """
    registry = get_unified_registry()
    integrity = registry.validate_monorepo_integrity()
    runtimes: List[RuntimeProbeStatus] = []

    # 1. Python runtime
    runtimes.append(
        RuntimeProbeStatus(
            name="python",
            available=True,
            detail=f"Python {sys.version.split()[0]}",
            path_or_endpoint=sys.executable,
        )
    )

    # 2. Node.js runtime
    node_bin = shutil.which("node") or ""
    node_detail = "not found on PATH"
    if node_bin:
        try:
            nv = subprocess.run([node_bin, "--version"], capture_output=True, text=True, timeout=5, check=False)
            node_detail = nv.stdout.strip() or "available"
        except OSError as exc:
            node_detail = str(exc)
    runtimes.append(
        RuntimeProbeStatus(
            name="node",
            available=bool(node_bin),
            detail=node_detail,
            path_or_endpoint=node_bin,
        )
    )

    # 3. Blender 5.2 LTS
    blender_adapter = BlenderAdapter()
    blender_ok = blender_adapter.health_check()
    runtimes.append(
        RuntimeProbeStatus(
            name="blender",
            available=blender_ok,
            detail="Blender headless ready" if blender_ok else "Blender binary unavailable",
            path_or_endpoint=blender_adapter.blender_bin,
        )
    )

    # 4. FFmpeg binary (PATH or imageio_ffmpeg)
    ffmpeg_bin = shutil.which("ffmpeg") or ""
    if not ffmpeg_bin:
        try:
            import imageio_ffmpeg

            ffmpeg_bin = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            ffmpeg_bin = ""
    runtimes.append(
        RuntimeProbeStatus(
            name="ffmpeg",
            available=bool(ffmpeg_bin),
            detail="FFmpeg encoder ready" if ffmpeg_bin else "FFmpeg not detected",
            path_or_endpoint=ffmpeg_bin,
        )
    )

    # 5. Live external bridges
    ue5_up = _probe_tcp_port("127.0.0.1", 30010)
    blender_mcp_up = _probe_tcp_port("127.0.0.1", 9876)
    bridges = [
        RuntimeProbeStatus(
            name="ue5_remote_control",
            available=ue5_up,
            detail="listening" if ue5_up else "offline (start UE5 Remote Control API or UE5MockServer)",
            path_or_endpoint="http://127.0.0.1:30010",
        ),
        RuntimeProbeStatus(
            name="aoe_blender_mcp_socket",
            available=blender_mcp_up,
            detail="listening" if blender_mcp_up else "offline (enable blender_mcp_addon.py in Blender)",
            path_or_endpoint="tcp://127.0.0.1:9876",
        ),
    ]

    return EnvironmentHealthReport(
        monorepo_valid=integrity.is_valid,
        total_subsystems=integrity.total_subsystems,
        total_mcp_tools=integrity.total_mcp_tools,
        total_procedural_generators=integrity.total_procedural_generators,
        runtimes=runtimes,
        bridges=bridges,
    )


def monorepo_inspect(
    action: Literal["health", "subsystems", "search", "describe"] = "health",
    query: str = "",
    domain: Optional[str] = None,
    tool_name: Optional[str] = None,
    include_details: bool = True,
) -> Union[
    EnvironmentHealthReport,
    MonorepoIntegrityReport,
    MonorepoToolSearchResult,
    MCPToolDetail,
]:
    """
    Inspect the unified 6-engine monorepo: runtime/bridge health, subsystems integrity, tool search, or full tool schema.

    Args:
        action: Inspection mode ('health', 'subsystems', 'search', or 'describe').
        query: Keyword filter used when action='search' (empty lists all registered tools).
        domain: Optional domain or subsystem ID filter used when action='search'.
        tool_name: Exact MCP tool name required when action='describe'.
        include_details: Include per-package integrity details when action='subsystems'.

    Returns:
        Typed Pydantic v2 report matching the selected inspection action.
    """
    clean_action = _validate_non_empty_str(action, "action").lower()
    if clean_action == "health":
        return check_environment_health()
    if clean_action == "subsystems":
        return list_monorepo_subsystems(include_details=include_details)
    if clean_action == "search":
        return search_monorepo_tools(query=query, domain=domain)
    if clean_action == "describe":
        if not tool_name:
            raise ValueError("tool_name is required when action='describe'")
        return describe_monorepo_tool(tool_name)
    raise ValueError(
        f"Unsupported monorepo_inspect action '{action}'. "
        "Choose from: 'health', 'subsystems', 'search', 'describe'."
    )


def execute_blender_generator(
    action: Literal["run", "dry_run", "list"] = "run",
    script_name: Optional[str] = None,
    category: Optional[str] = None,
    output_dir: Optional[str] = None,
    extra_args: Optional[List[str]] = None,
    timeout_seconds: int = 300,
) -> BlenderGeneratorResult:
    """
    List, dry-run validate, or execute canonical procedural Blender scripts in ``packages/blender-procedural-lab/``.

    Enforces strict path confinement inside ``packages/blender-procedural-lab/`` and always
    runs Blender with ``--factory-startup -b -P`` plus portable ``IANIMATION_OUT_DIR`` env.

    Args:
        action: Operation mode: 'list' available canonical scripts, 'dry_run' syntax/command check, or 'run' in headless Blender.
        script_name: Script filename (e.g. 'generar_material_test_bench_v5.py') or relative path (required for 'run' and 'dry_run').
        category: Optional substring filter on relative script path when action='list'.
        output_dir: Optional workspace-confined output directory override.
        extra_args: Optional CLI arguments forwarded to the Blender script after ``--``.
        timeout_seconds: Maximum execution time in seconds (5..1800).

    Returns:
        BlenderGeneratorResult with status, available_scripts (for 'list'), command, syntax check, and captured output tails.
    """
    clean_action = _validate_non_empty_str(action, "action").lower()
    if clean_action not in ("run", "dry_run", "list"):
        raise ValueError(f"Unsupported action '{action}'. Choose from: 'run', 'dry_run', 'list'.")
    if not (5 <= int(timeout_seconds) <= 1800):
        raise ValueError(f"timeout_seconds must be between 5 and 1800, got {timeout_seconds}")

    registry = get_unified_registry()
    lab_runner_dir = _confine_to_root(registry.root, "packages/blender-procedural-lab")
    if str(lab_runner_dir) not in sys.path:
        sys.path.insert(0, str(lab_runner_dir))

    import run_generator as bpl_runner  # type: ignore[import-not-found]

    if clean_action == "list":
        by_cat = bpl_runner.discover_scripts(category)
        scripts = [
            f"{cat}/{sp.name}"
            for cat, paths in by_cat.items()
            for sp in paths
        ]
        return BlenderGeneratorResult(
            status="listed",
            script_name=category or "*",
            script_path=str(lab_runner_dir),
            output_dir="",
            command=[],
            syntax_valid=True,
            returncode=0,
            available_scripts=scripts,
        )

    if not script_name:
        raise ValueError(f"script_name is required when action='{clean_action}'")
    clean_script = _validate_non_empty_str(script_name, "script_name")

    confined_out: Optional[str] = None
    if output_dir is not None:
        clean_out = _validate_non_empty_str(output_dir, "output_dir")
        confined_out = str(_confine_to_root(registry.root, clean_out))

    raw_res = bpl_runner.run_generator(
        script_name=clean_script,
        output_dir=confined_out,
        extra_args=extra_args,
        dry_run=(clean_action == "dry_run"),
        timeout_seconds=timeout_seconds,
    )
    return BlenderGeneratorResult(
        status=str(raw_res.get("status", "error")),
        script_name=clean_script,
        script_path=str(raw_res.get("script_path", "")),
        output_dir=str(raw_res.get("output_dir", "")),
        command=[str(c) for c in raw_res.get("command", [])],  # type: ignore[union-attr]
        syntax_valid=bool(raw_res.get("syntax_valid", True)),
        returncode=int(raw_res.get("returncode", 0)),  # type: ignore[arg-type]
        stdout_tail=str(raw_res.get("stdout_tail", "")),
        stderr_tail=str(raw_res.get("stderr_tail", "")),
    )
