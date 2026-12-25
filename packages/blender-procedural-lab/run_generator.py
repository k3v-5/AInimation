"""Standardized headless CLI runner & cataloger for Blender 5.2 Procedural Lab (canonical scripts).

Provides safe path-confined discovery, syntax verification, and headless execution via:
    blender --factory-startup -b -P <script.py>

Also injects ``IANIMATION_MONOREPO_ROOT`` and ``IANIMATION_OUT_DIR`` environment variables
for portable outputs without requiring legacy workspace paths.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import py_compile
import shutil
import subprocess
import sys
from typing import Dict, List, Optional, Tuple

LAB_ROOT = Path(__file__).resolve().parent
MONOREPO_ROOT = LAB_ROOT.parents[1]
SCRIPT_CATEGORIES: Tuple[str, ...] = (
    "generators/characters_and_rigs",
    "generators/animations_and_ik",
    "generators/pbr_textures_and_benches",
    "generators/modular_kits_and_props",
    "exporters",
)


def resolve_blender_binary() -> str:
    """Locate Blender 5.2+ executable across Windows and POSIX environments."""
    env_bin = os.getenv("BLENDER_BIN")
    if env_bin and Path(env_bin).is_file():
        return str(Path(env_bin).resolve())
    for candidate in (
        Path(r"E:\Blender\blender.exe"),
        Path(r"D:\Blender\blender.exe"),
        Path(r"C:\Blender\blender.exe"),
        Path(r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"),
    ):
        if candidate.is_file():
            return str(candidate.resolve())
    which_b = shutil.which("blender")
    return which_b or "blender"


def discover_scripts(category: Optional[str] = None) -> Dict[str, List[Path]]:
    """Discover all valid Python generator/exporter scripts organized by category."""
    catalog: Dict[str, List[Path]] = {}
    for rel_cat in SCRIPT_CATEGORIES:
        if category and category.lower() not in rel_cat.lower():
            continue
        cat_dir = LAB_ROOT / rel_cat
        if cat_dir.is_dir():
            catalog[rel_cat] = sorted(p for p in cat_dir.glob("*.py") if p.stat().st_size > 0)
    return catalog


def resolve_script_confined(script_name: str) -> Path:
    """Resolve a generator script by basename or relative path strictly within LAB_ROOT."""
    if not script_name or not script_name.strip() or "\x00" in script_name:
        raise ValueError("script_name must be a non-empty string.")
    cleaned = script_name.strip().replace("\\", "/")
    if not cleaned.endswith(".py"):
        cleaned = f"{cleaned}.py"

    # Direct relative path inside LAB_ROOT
    direct = (LAB_ROOT / cleaned).resolve()
    try:
        direct.relative_to(LAB_ROOT.resolve())
        if direct.is_file():
            return direct
    except ValueError as exc:
        raise ValueError(f"Path traversal rejected: '{script_name}' escapes '{LAB_ROOT}'") from exc

    # Search by exact filename across all 5 categories
    target_name = Path(cleaned).name
    matches = [p for scripts in discover_scripts().values() for p in scripts if p.name == target_name]
    if not matches:
        raise FileNotFoundError(f"Generator script '{script_name}' not found in {LAB_ROOT}")
    return matches[0]


def run_generator(
    script_name: str,
    output_dir: Optional[str] = None,
    extra_args: Optional[List[str]] = None,
    dry_run: bool = False,
    timeout_seconds: int = 300,
) -> Dict[str, object]:
    """Run or dry-run a procedural Blender script headlessly with portable env injection."""
    script_path = resolve_script_confined(script_name)
    py_compile.compile(str(script_path), doraise=True)

    blender_bin = resolve_blender_binary()
    cmd: List[str] = [blender_bin, "--factory-startup", "-b", "-P", str(script_path)]
    if extra_args:
        cmd.append("--")
        cmd.extend(extra_args)

    out_path = Path(output_dir).resolve() if output_dir else (MONOREPO_ROOT / "outputs" / "blender_lab").resolve()
    if dry_run:
        return {
            "status": "dry_run_ok",
            "script_path": str(script_path),
            "command": cmd,
            "output_dir": str(out_path),
            "syntax_valid": True,
        }

    out_path.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    env["IANIMATION_MONOREPO_ROOT"] = str(MONOREPO_ROOT)
    env["IANIMATION_OUT_DIR"] = str(out_path)

    proc = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout_seconds,
        env=env,
        check=False,
    )
    return {
        "status": "success" if proc.returncode == 0 else "error",
        "returncode": proc.returncode,
        "script_path": str(script_path),
        "command": cmd,
        "output_dir": str(out_path),
        "stdout_tail": proc.stdout[-1500:],
        "stderr_tail": proc.stderr[-1500:],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="IANIMATION Blender 5.2 Procedural Lab Runner")
    parser.add_argument("--list", action="store_true", help="List all canonical active scripts by category")
    parser.add_argument("--category", type=str, default=None, help="Filter category substring")
    parser.add_argument("--script", type=str, default=None, help="Script name or relative path to execute")
    parser.add_argument("--output-dir", type=str, default=None, help="Output directory env override")
    parser.add_argument("--dry-run", action="store_true", help="Validate syntax and print Blender command only")
    parser.add_argument("--timeout", type=int, default=300, help="Subprocess timeout in seconds")
    args = parser.parse_args()

    if args.list or not args.script:
        cat = discover_scripts(args.category)
        total = sum(len(v) for v in cat.values())
        print(f"Blender Procedural Lab — {total} scripts:")
        for k, scripts in cat.items():
            print(f"\n[{k}] ({len(scripts)})")
            for sp in scripts:
                print(f"  - {sp.name}")
        return 0

    result = run_generator(
        script_name=args.script,
        output_dir=args.output_dir,
        dry_run=args.dry_run,
        timeout_seconds=args.timeout,
    )
    import json

    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("success", "dry_run_ok") else 1


if __name__ == "__main__":
    sys.exit(main())
