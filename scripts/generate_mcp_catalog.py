"""Deterministic Source-of-Truth MCP Catalog Generator for IANIMATION (6 Engines / 40 Consolidated MCP Tools).

Introspects live Python servers, TypeScript/JavaScript consolidated MCP tool definitions
(including exact ``enum`` action lists), and canonical Blender procedural generator docstrings
to emit an exhaustive, zero-drift ``docs/MCP_CATALOG.md`` and update ``README.md``.

Usage:
    C:\\Python314\\python.exe scripts\\generate_mcp_catalog.py --update-readme
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Dict, List, Tuple

MONOREPO_ROOT = Path(__file__).resolve().parents[1]
if str(MONOREPO_ROOT) not in sys.path:
    sys.path.insert(0, str(MONOREPO_ROOT))

from backend.mcp.server import mcp_server  # noqa: E402
from backend.mcp.unified_registry import get_unified_registry  # noqa: E402


def _escape_md(text: str) -> str:
    """Clean single-line Markdown table cell string."""
    cleaned = " ".join(text.strip().splitlines())
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.replace("|", "\\|")


def _format_params_from_json_schema(input_schema: Dict[str, object]) -> str:
    """Render concise Markdown parameter signature (including enum choices) from JSON Schema."""
    props_raw = input_schema.get("properties")
    req_raw = input_schema.get("required")
    props: Dict[str, object] = props_raw if isinstance(props_raw, dict) else {}
    required: set[str] = set(req_raw) if isinstance(req_raw, list) else set()
    if not props:
        return "*(sin parámetros)*"
    parts: List[str] = []
    for pname, pval in props.items():
        ptype = "object"
        extra = ""
        if isinstance(pval, dict):
            ptype = str(pval.get("type", "object"))
            if isinstance(pval.get("enum"), list):
                enums = "|".join(str(v) for v in pval["enum"])
                extra = f"({enums})"
            elif "default" in pval and pname not in required:
                extra = f"={json.dumps(pval['default'])}"
        star = "*" if pname in required else ""
        parts.append(f"`{pname}{star}: {ptype}{extra}`")
    return ", ".join(parts)


def _extract_adobe_consolidated_params() -> Dict[str, str]:
    """Extract parameter signatures and enum modes/actions from packages/adobe-suite/src/tools/consolidatedTools.ts."""
    out: Dict[str, str] = {}
    ts_file = MONOREPO_ROOT / "packages" / "adobe-suite" / "src" / "tools" / "consolidatedTools.ts"
    if not ts_file.is_file():
        return out
    txt = ts_file.read_text(encoding="utf-8", errors="ignore")
    matches = list(re.finditer(r"^\s{4}name:\s*'([a-zA-Z0-9_-]+)'", txt, re.M))
    for idx, m in enumerate(matches):
        tname = m.group(1)
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
        block = txt[start:end]

        req_m = re.search(r"required:\s*\[([^\]]*)\]", block)
        req_set = set(re.findall(r"'([a-zA-Z0-9_]+)'", req_m.group(1))) if req_m else set()

        enum_m = re.search(r"([a-zA-Z0-9_]+):\s*\{\s*type:\s*'string',\s*enum:\s*\[([^\]]+)\]", block, re.S)
        params: List[str] = []
        if enum_m:
            ekey = enum_m.group(1)
            evals = re.findall(r"'([^']+)'", enum_m.group(2))
            star = "*" if ekey in req_set else ""
            params.append(f"`{ekey}{star}: enum({'|'.join(evals)})`")

        other_props = re.findall(r"^\s{8}([a-zA-Z0-9_]+):\s*\{\s*type:\s*'([a-z]+)'", block, re.M)
        shown = 0
        for pname, ptype in other_props:
            if enum_m and pname == enum_m.group(1):
                continue
            if shown >= 5:
                params.append("`…`")
                break
            star = "*" if pname in req_set else ""
            params.append(f"`{pname}{star}: {ptype}`")
            shown += 1

        out[tname] = ", ".join(params) if params else "*(ver schema TS)*"
    return out


def _extract_motion_vfx_consolidated_params() -> Dict[str, str]:
    """Extract consolidated Zod enum actions + payload from packages/motion-vfx/src/mcp/registry.ts."""
    out: Dict[str, str] = {}
    reg_file = MONOREPO_ROOT / "packages" / "motion-vfx" / "src" / "mcp" / "registry.ts"
    if not reg_file.is_file():
        return out
    txt = reg_file.read_text(encoding="utf-8", errors="ignore")
    matches = list(re.finditer(r'server\.tool\(\s*"([a-zA-Z0-9_-]+)"', txt))
    for idx, m in enumerate(matches):
        tname = m.group(1)
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
        block = txt[start:end]
        enum_m = re.search(r"action:\s*z\.enum\(\[(.*?)\]\)", block, re.S)
        if enum_m:
            vals = re.findall(r'"([^"]+)"', enum_m.group(1))
            out[tname] = f"`action*: enum({'|'.join(vals)})`, `payload: object`"
        else:
            out[tname] = "`payload: object`"
    return out


def _extract_styk_consolidated_params() -> Dict[str, str]:
    """Extract consolidated Zod v4 enum actions + params from stykanimate-mcp/src/server.js."""
    out: Dict[str, str] = {}
    srv_file = MONOREPO_ROOT / "packages" / "stick-animator" / "stykanimate-mcp" / "src" / "server.js"
    if not srv_file.is_file():
        return out
    txt = srv_file.read_text(encoding="utf-8", errors="ignore")
    matches = list(re.finditer(r"registerGuarded\(\s*'([a-zA-Z0-9_-]+)'", txt))
    for idx, m in enumerate(matches):
        tname = m.group(1)
        start = m.start()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
        block = txt[start:end]
        if re.search(r"inputSchema:\s*z\.object\(\s*\{\s*\}\s*\)", block):
            out[tname] = "*(sin parámetros)*"
            continue
        enum_m = re.search(r"\.enum\(\[(.*?)\]\)", block, re.S)
        if enum_m:
            vals = re.findall(r"'([^']+)'", enum_m.group(1))
            out[tname] = f"`action*: enum({'|'.join(vals)})`, `params: object`"
        else:
            out[tname] = "`params: object`"
    return out


def _extract_aoe_tool_schemas() -> Dict[str, Dict[str, object]]:
    """Introspect all 6 consolidated AOE MCP tools live from packages/asset-orchestration-engine/mcp/server.py."""
    proc = subprocess.run(
        [sys.executable, str(MONOREPO_ROOT / "packages/asset-orchestration-engine/mcp/server.py"), "--list-tools"],
        capture_output=True,
        text=True,
        check=True,
    )
    payload = json.loads(proc.stdout)
    return {str(t["name"]): t for t in payload.get("tools", [])}


def _extract_py_docstring_summary(py_file: Path) -> str:
    """Safely extract the first informative line of module docstring via AST without executing script."""
    try:
        tree = ast.parse(py_file.read_text(encoding="utf-8", errors="ignore"))
        doc = ast.get_docstring(tree)
        if doc:
            for raw_line in doc.splitlines():
                candidate = raw_line.strip(" \t=-_*#")
                if not candidate or candidate.lower() == py_file.name.lower() or candidate.endswith(".py"):
                    continue
                return _escape_md(candidate[:110])
    except SyntaxError:
        pass
    return "Generador procedural headless Blender 5.2 LTS."


def _blender_category_counts() -> List[Tuple[str, str, List[Path]]]:
    """Collect canonical active scripts in packages/blender-procedural-lab/{generators,exporters}."""
    bpl_root = MONOREPO_ROOT / "packages" / "blender-procedural-lab"
    categories: List[Tuple[str, str]] = [
        ("generators/characters_and_rigs", "Personajes Riggeados y Estilización 3D"),
        ("generators/animations_and_ik", "Animaciones, Locomoción y Solvers IK Bimanuales"),
        ("generators/pbr_textures_and_benches", "Shader Balls, Trim Sheets y Mapas PBR 2K"),
        ("generators/modular_kits_and_props", "Kits Modulares 90 Activos, Props, Bestiario y Armas"),
        ("exporters", "Exportadores Automáticos FBX para Unreal Engine 5"),
    ]
    rows: List[Tuple[str, str, List[Path]]] = []
    for rel_cat, title in categories:
        cat_dir = bpl_root / rel_cat
        scripts = sorted(p for p in cat_dir.glob("*.py") if p.stat().st_size > 0) if cat_dir.is_dir() else []
        rows.append((rel_cat, title, scripts))
    return rows


def generate_catalog() -> Path:
    """Build and write docs/MCP_CATALOG.md with all 40 consolidated MCP tools + canonical Blender scripts."""
    reg = get_unified_registry()
    integrity = reg.validate_monorepo_integrity()

    ian_schemas = {str(t["name"]): t for t in mcp_server.get_all_tool_schemas()}
    adobe_params = _extract_adobe_consolidated_params()
    mv_params = _extract_motion_vfx_consolidated_params()
    styk_params = _extract_styk_consolidated_params()
    aoe_schemas = _extract_aoe_tool_schemas()
    bpl_cats = _blender_category_counts()

    lines: List[str] = [
        "# Catálogo Maestro de Herramientas MCP Consolidadas y Generadores Procedurales (`MCP_CATALOG.md`)",
        "",
        f"> **Índice Auto-Verificado desde Código Fuente (Consolidación v2, cero `--legacy-tools`)**: **{integrity.total_mcp_tools} herramientas MCP consolidadas** distribuidas en **5 servidores MCP stdio JSON-RPC 2.0** (reducidas desde 174 tools fragmentadas — **−77%** sin perder capacidades) + **{integrity.total_procedural_generators} scripts canónicos activos en Blender 5.2 LTS** (`40` borradores obsoletos archivados en `archive/`).",
        "> Configuración unificada lista para clientes MCP: [`mcp_servers.config.json`](../mcp_servers.config.json) · Generado determinísticamente por [`scripts/generate_mcp_catalog.py`](../scripts/generate_mcp_catalog.py).",
        "> Convención de parámetros: `*` indica parámetro obligatorio.",
        "",
        "---",
        "",
        "## Resumen Ejecutivo de los 6 Subsistemas",
        "",
        "| # | Servidor / Subsistema | ID | Runtime | Superficie Activa | Entrypoint MCP / CLI | README |",
        "| :---: | :--- | :--- | :--- | :---: | :--- | :--- |",
    ]

    for idx, sub in enumerate(reg.list_subsystems(), start=1):
        qty = (
            f"**{integrity.total_procedural_generators} scripts `.py`**"
            if sub.id == "blender-procedural-lab"
            else f"**{sub.tool_count} tools MCP**"
        )
        lines.append(
            f"| {idx} | **{sub.name}** | `{sub.id}` | `{sub.runtime}` | {qty} | `{sub.entrypoint}` | [`README.md`](../{sub.readme_path}) |"
        )

    lines.extend(["", "---", ""])

    mcp_subs = [s for s in reg.list_subsystems() if s.id != "blender-procedural-lab"]
    for s_idx, sub in enumerate(mcp_subs, start=1):
        cmd_str = f"`{sub.command} {' '.join(sub.args)}`"
        lines.extend(
            [
                f"## {s_idx}. `{sub.id}` — {sub.name} ({sub.tool_count} Tools MCP)",
                "",
                f"- **Comando MCP (`stdio`)**: {cmd_str}",
                f"- **Entrypoint**: [`{sub.entrypoint}`](../{sub.entrypoint})",
                f"- **Documentación del Paquete**: [`{sub.readme_path}`](../{sub.readme_path})",
                "",
                "| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |",
                "| :---: | :--- | :--- | :--- | :--- |",
            ]
        )
        for t_idx, tool in enumerate(sub.tools, start=1):
            param_cell = "*(ver schema)*"
            desc_cell = _escape_md(tool.description)

            if sub.id == "ianimation-3d" and tool.name in ian_schemas:
                sch = ian_schemas[tool.name]
                inp = sch.get("inputSchema", {})
                param_cell = _format_params_from_json_schema(inp if isinstance(inp, dict) else {})
            elif sub.id == "adobe-animation-mcp" and tool.name in adobe_params:
                param_cell = adobe_params[tool.name]
            elif sub.id == "after-effects-motion-engine" and tool.name in mv_params:
                param_cell = mv_params[tool.name]
            elif sub.id == "stykanimate-mcp" and tool.name in styk_params:
                param_cell = styk_params[tool.name]
            elif sub.id == "aoe-blender-mcp" and tool.name in aoe_schemas:
                sch = aoe_schemas[tool.name]
                inp = sch.get("inputSchema", {})
                param_cell = _format_params_from_json_schema(inp if isinstance(inp, dict) else {})

            lines.append(
                f"| {t_idx} | `{tool.name}` | `{tool.category}` | {param_cell} | {desc_cell} |"
            )
        lines.extend(["", "---", ""])

    lines.extend(
        [
            f"## 6. `blender-procedural-lab` — Laboratorio Procedural Blender 5.2 LTS ({integrity.total_procedural_generators} Scripts Canónicos `.py`)",
            "",
            "- **Runner estandarizado CLI**: `python packages/blender-procedural-lab/run_generator.py --list` / `--script <nombre.py> [--dry-run]`",
            "- **Invocación vía MCP**: `execute_blender_generator(action=\"list\"|\"dry_run\"|\"run\", script_name=\"...\")` en `ianimation-3d`",
            "- **Iteraciones obsoletas archivadas**: `40` scripts antiguos (`v1..v10`, prototipos `test_*.py`) movidos a [`packages/blender-procedural-lab/archive/`](../packages/blender-procedural-lab/archive/README.md).",
            "",
        ]
    )

    for rel_cat, title, scripts in bpl_cats:
        lines.extend(
            [
                f"### `{rel_cat}/` — {title} ({len(scripts)} scripts)",
                "",
                "| # | Script | Resumen Extraído |",
                "| :---: | :--- | :--- |",
            ]
        )
        for idx_s, sp in enumerate(scripts, start=1):
            summary = _extract_py_docstring_summary(sp)
            rel_link = f"../packages/blender-procedural-lab/{rel_cat}/{sp.name}"
            lines.append(f"| {idx_s} | [`{sp.name}`]({rel_link}) | {summary} |")
        lines.append("")

    out_path = MONOREPO_ROOT / "docs" / "MCP_CATALOG.md"
    out_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Generated {out_path} ({integrity.total_mcp_tools} consolidated MCP tools + {integrity.total_procedural_generators} canonical Blender scripts)")

    if "--update-readme" in sys.argv:
        update_readme_tools_section(reg, integrity.total_procedural_generators, adobe_params, mv_params, styk_params, aoe_schemas, bpl_cats)

    return out_path


def update_readme_tools_section(
    reg: object,
    total_generators: int,
    adobe_params: Dict[str, str],
    mv_params: Dict[str, str],
    styk_params: Dict[str, str],
    aoe_schemas: Dict[str, Dict[str, object]],
    bpl_cats: List[Tuple[str, str, List[Path]]],
) -> None:
    """Inject complete, zero-drift tables of all 40 consolidated MCP tools directly into README.md."""
    readme_path = MONOREPO_ROOT / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    start_marker = "<!-- BEGIN_ALL_TOOLS_REFERENCE -->"
    end_marker = "<!-- END_ALL_TOOLS_REFERENCE -->"
    if start_marker not in content or end_marker not in content:
        raise RuntimeError("README.md is missing BEGIN/END_ALL_TOOLS_REFERENCE markers.")

    ian_schemas = {str(t["name"]): t for t in mcp_server.get_all_tool_schemas()}

    block: List[str] = [start_marker, ""]
    subsystems = reg.list_subsystems()  # type: ignore[attr-defined]
    mcp_subs = [s for s in subsystems if s.id != "blender-procedural-lab"]

    # With only 40 consolidated tools total, every server fits cleanly directly in README without burying behind <details>!
    for idx, sub in enumerate(mcp_subs, start=1):
        block.extend(
            [
                f"### 4.{idx} `{sub.id}` — {sub.name} ({sub.tool_count} Tools MCP)",
                "",
                f"- **Comando MCP**: `{sub.command} {' '.join(sub.args)}` · **Entrypoint**: [`{sub.entrypoint}`]({sub.entrypoint})",
                "",
                "| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |",
                "| :---: | :--- | :--- | :--- | :--- |",
            ]
        )
        for t_idx, tool in enumerate(sub.tools, start=1):
            pcell = "*(ver schema)*"
            if sub.id == "ianimation-3d" and tool.name in ian_schemas:
                inp = ian_schemas[tool.name].get("inputSchema", {})
                pcell = _format_params_from_json_schema(inp if isinstance(inp, dict) else {})
            elif sub.id == "adobe-animation-mcp" and tool.name in adobe_params:
                pcell = adobe_params[tool.name]
            elif sub.id == "after-effects-motion-engine" and tool.name in mv_params:
                pcell = mv_params[tool.name]
            elif sub.id == "stykanimate-mcp" and tool.name in styk_params:
                pcell = styk_params[tool.name]
            elif sub.id == "aoe-blender-mcp" and tool.name in aoe_schemas:
                inp = aoe_schemas[tool.name].get("inputSchema", {})
                pcell = _format_params_from_json_schema(inp if isinstance(inp, dict) else {})

            block.append(
                f"| {t_idx} | `{tool.name}` | `{tool.category}` | {pcell} | {_escape_md(tool.description)} |"
            )
        block.append("")

    block.extend(
        [
            f"### 4.6 `blender-procedural-lab` — Generadores y Exportadores Canónicos Blender 5.2 ({total_generators} Scripts `.py`)",
            "",
            "- **Ejecución segura CLI**: `python packages/blender-procedural-lab/run_generator.py --list` / `--script <nombre.py> [--dry-run]`",
            "- **Ejecución vía MCP**: `execute_blender_generator(action=\"list\"|\"dry_run\"|\"run\", script_name=\"...\")` en `ianimation-3d`",
            "- **Higiene del catálogo**: 40 borradores/iteraciones obsoletas (`v1..v10`, `test_*.py`) fueron archivados en [`packages/blender-procedural-lab/archive/`](packages/blender-procedural-lab/archive/README.md).",
            "",
            "| Categoría | Cantidad Activa | Ejemplos Canónicos |",
            "| :--- | :---: | :--- |",
        ]
    )
    for rel_cat, _title, scripts in bpl_cats:
        examples = ", ".join(f"`{sp.name}`" for sp in scripts[:3])
        block.append(f"| `{rel_cat}/` | **{len(scripts)}** | {examples} |")

    block.extend(
        [
            "",
            f"Lista completa de los {total_generators} scripts canónicos con enlaces directos en [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md).",
            "",
            end_marker,
        ]
    )

    pre = content.split(start_marker, 1)[0]
    post = content.split(end_marker, 1)[1]
    readme_path.write_text(pre + "\n".join(block) + post, encoding="utf-8")
    print(f"Updated {readme_path} with all {sum(s.tool_count for s in mcp_subs)} consolidated MCP tools + {total_generators} canonical scripts.")


if __name__ == "__main__":
    generate_catalog()
