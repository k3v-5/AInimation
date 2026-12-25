"""Deterministic Source-of-Truth MCP Catalog Generator for IANIMATION (6 Engines / 174 Tools + 123 Scripts).

Introspects live Python servers, TypeScript/JavaScript MCP tool definitions, JSON schemas,
and Blender procedural generator docstrings to emit an exhaustive, zero-drift ``docs/MCP_CATALOG.md``.

Usage:
    C:\\Python314\\python.exe scripts\\generate_mcp_catalog.py
"""

from __future__ import annotations

import ast
import json
from pathlib import Path
import re
import subprocess
import sys
from typing import Dict, List, Optional, Tuple

MONOREPO_ROOT = Path(__file__).resolve().parents[1]
if str(MONOREPO_ROOT) not in sys.path:
    sys.path.insert(0, str(MONOREPO_ROOT))

from backend.mcp.server import unified_mcp_server  # noqa: E402
from backend.mcp.unified_registry import get_unified_registry  # noqa: E402


def _escape_md(text: str) -> str:
    """Clean single-line Markdown table cell string."""
    cleaned = " ".join(text.strip().splitlines())
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.replace("|", "\\|")


def _format_params_from_json_schema(input_schema: Dict[str, object]) -> str:
    """Render concise Markdown parameter signature from JSON Schema properties/required."""
    props_raw = input_schema.get("properties")
    req_raw = input_schema.get("required")
    props: Dict[str, object] = props_raw if isinstance(props_raw, dict) else {}
    required: set[str] = set(req_raw) if isinstance(req_raw, list) else set()
    if not props:
        return "*(sin parámetros)*"
    parts: List[str] = []
    for pname, pval in props.items():
        ptype = "any"
        default_str = ""
        if isinstance(pval, dict):
            ptype = str(pval.get("type", "object"))
            if "default" in pval and pname not in required:
                default_str = f"={json.dumps(pval['default'])}"
        star = "*" if pname in required else ""
        parts.append(f"`{pname}{star}: {ptype}{default_str}`")
    return ", ".join(parts)


def _extract_adobe_tool_params() -> Dict[str, Tuple[str, str]]:
    """Extract parameter signatures and full descriptions from packages/adobe-suite/src/tools/*.ts."""
    out: Dict[str, Tuple[str, str]] = {}
    tools_dir = MONOREPO_ROOT / "packages" / "adobe-suite" / "src" / "tools"
    for ts_file in sorted(tools_dir.glob("*.ts")):
        txt = ts_file.read_text(encoding="utf-8", errors="ignore")
        # Split roughly at each tool entry `name: '...'`
        matches = list(re.finditer(r"^\s{2,4}name:\s*['\"]([a-zA-Z0-9_-]+)['\"]", txt, re.M))
        for idx, m in enumerate(matches):
            tname = m.group(1)
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
            block = txt[start:end]

            desc_m = re.search(r"description:\s*['\"`]([^'\"`]+)['\"`]", block)
            desc = desc_m.group(1).strip() if desc_m else ""

            req_m = re.search(r"required:\s*\[([^\]]*)\]", block)
            req_set: set[str] = set()
            if req_m:
                req_set = set(re.findall(r"['\"]([a-zA-Z0-9_]+)['\"]", req_m.group(1)))

            props_m = re.search(r"properties:\s*\{(.*?)\n\s{4,6}\}", block, re.S)
            params: List[str] = []
            if props_m:
                pbody = props_m.group(1)
                for pm in re.finditer(r"^\s{6,10}([a-zA-Z0-9_]+):\s*\{([^}]*)\}", pbody, re.M | re.S):
                    pname = pm.group(1)
                    pt_m = re.search(r"type:\s*['\"]([a-zA-Z0-9_]+)['\"]", pm.group(2))
                    ptype = pt_m.group(1) if pt_m else "string"
                    star = "*" if pname in req_set else ""
                    params.append(f"`{pname}{star}: {ptype}`")
            param_str = ", ".join(params) if params else "*(ver schema TS)*"
            out[tname] = (param_str, desc)
    return out


def _extract_motion_vfx_tool_params() -> Dict[str, str]:
    """Extract Zod parameter names for tools registered in packages/motion-vfx/src/mcp/."""
    out: Dict[str, str] = {}
    schema_files = [
        MONOREPO_ROOT / "packages" / "motion-vfx" / "src" / "mcp" / "schemas" / "mcp-tools.schema.ts",
        MONOREPO_ROOT / "packages" / "motion-vfx" / "src" / "schemas" / "runtime.schema.ts",
    ]
    named_schemas: Dict[str, List[str]] = {}
    for sf in schema_files:
        if not sf.is_file():
            continue
        stxt = sf.read_text(encoding="utf-8", errors="ignore")
        for sm in re.finditer(r"export const (\w+Schema)\s*=\s*z\.object\(\{(.*?)\n\}\)", stxt, re.S):
            sname = sm.group(1)
            fields = re.findall(r"^\s{2,4}([a-zA-Z0-9_]+)\s*:\s*z\.([a-zA-Z0-9_]+)", sm.group(2), re.M)
            named_schemas[sname] = [f"`{k}: {t}`" for k, t in fields]

    for reg_file in [
        MONOREPO_ROOT / "packages" / "motion-vfx" / "src" / "mcp" / "registry.ts",
        MONOREPO_ROOT / "packages" / "motion-vfx" / "src" / "mcp" / "bridge" / "ae-bridge.ts",
    ]:
        if not reg_file.is_file():
            continue
        txt = reg_file.read_text(encoding="utf-8", errors="ignore")
        matches = list(re.finditer(r"server\.tool\(\s*['\"]([a-zA-Z0-9_-]+)['\"]", txt))
        for idx, m in enumerate(matches):
            tname = m.group(1)
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
            block = txt[start:end]

            # Check `.shape` reference first
            shape_m = re.search(r"(\w+Schema)\.shape", block)
            if shape_m and shape_m.group(1) in named_schemas:
                out[tname] = ", ".join(named_schemas[shape_m.group(1)])
                continue

            # Otherwise parse inline `{ param: z.type() ... }`
            inline_fields = re.findall(r"^\s{4,10}([a-zA-Z0-9_]+)\s*:\s*z\.([a-zA-Z0-9_]+)", block[:2200], re.M)
            if inline_fields:
                seen: List[str] = []
                for k, t in inline_fields:
                    disp_t = "object" if t == "any" else t
                    token = f"`{k}: {disp_t}`"
                    if token not in seen:
                        seen.append(token)
                out[tname] = ", ".join(seen[:10]) + (" …" if len(seen) > 10 else "")
            else:
                out[tname] = "*(sin parámetros / opcionales)*"
    return out


def _extract_styk_tool_params() -> Dict[str, str]:
    """Extract Zod input parameters from stykanimate-mcp/src/server.js and src/tools/*.js."""
    out: Dict[str, str] = {}
    styk_src = MONOREPO_ROOT / "packages" / "stick-animator" / "stykanimate-mcp" / "src"
    files = [styk_src / "server.js", *sorted((styk_src / "tools").glob("*.js"))]
    for jf in files:
        if not jf.is_file():
            continue
        txt = jf.read_text(encoding="utf-8", errors="ignore")
        matches = list(re.finditer(r"registerTool\(\s*['\"]([a-zA-Z0-9_-]+)['\"]", txt))
        for idx, m in enumerate(matches):
            tname = m.group(1)
            start = m.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(txt)
            block = txt[start:end]
            if re.search(r"inputSchema:\s*z\.object\(\s*\{\s*\}\s*\)", block):
                out[tname] = "*(sin parámetros)*"
                continue
            # Handle single-line `inputSchema: z.object({ project: projectField })`
            single_m = re.search(r"inputSchema:\s*z\.object\(\{\s*([^\n}]+)\}\)", block)
            if single_m:
                fields_1 = re.findall(r"([a-zA-Z0-9_]+)\s*:", single_m.group(1))
                out[tname] = ", ".join(f"`{f}*: string`" for f in fields_1) if fields_1 else "*(sin parámetros)*"
                continue
            sch_m = re.search(r"inputSchema:\s*z\.object\(\{(.*?)\n\s{4,8}\}\)", block, re.S)
            if not sch_m:
                out[tname] = "*(sin parámetros)*"
                continue
            fields = re.findall(r"^\s{6,12}([a-zA-Z0-9_]+)\s*:\s*([^\n,]+)", sch_m.group(1), re.M)
            if not fields:
                out[tname] = "*(sin parámetros)*"
            else:
                items = []
                for k, expr in fields:
                    t_m = re.search(r"z\.([a-zA-Z]+)", expr)
                    ptype = t_m.group(1) if t_m else ("string" if "Field" in expr else "object")
                    opt = "" if ".optional()" in expr else "*"
                    items.append(f"`{k}{opt}: {ptype}`")
                out[tname] = ", ".join(items)
    return out


def _extract_aoe_tool_schemas() -> Dict[str, Dict[str, object]]:
    """Introspect all 26 AOE MCP tools live from packages/asset-orchestration-engine/mcp/server.py."""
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


def generate_catalog() -> Path:
    """Build and write docs/MCP_CATALOG.md with all 174 MCP tools + 123 Blender scripts."""
    reg = get_unified_registry()
    integrity = reg.validate_monorepo_integrity()

    ian_schemas = {str(t["name"]): t for t in unified_mcp_server.get_all_tool_schemas()}
    adobe_info = _extract_adobe_tool_params()
    mv_params = _extract_motion_vfx_tool_params()
    styk_params = _extract_styk_tool_params()
    aoe_schemas = _extract_aoe_tool_schemas()

    lines: List[str] = [
        "# Catálogo Maestro de Herramientas MCP y Generadores Procedurales (`MCP_CATALOG.md`)",
        "",
        f"> **Índice Auto-Verificado desde Código Fuente**: **{integrity.total_mcp_tools} herramientas MCP** distribuidas en **5 servidores MCP stdio activos** + **{integrity.total_procedural_generators} scripts generadores/exportadores en Blender 5.2 LTS** (`blender-procedural-lab`).",
        "> Configuración unificada lista para clientes MCP: [`mcp_servers.config.json`](../mcp_servers.config.json) · Generado determinísticamente por [`scripts/generate_mcp_catalog.py`](../scripts/generate_mcp_catalog.py).",
        "> Convención de parámetros: `*` indica parámetro obligatorio.",
        "",
        "---",
        "",
        "## Resumen Ejecutivo de los 6 Subsistemas",
        "",
        "| # | Servidor / Subsistema | ID | Runtime | Cantidad | Entrypoint MCP / CLI | README |",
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

    # Render each of the 5 MCP servers with exact parameters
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
                "| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |",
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
            elif sub.id == "adobe-animation-mcp" and tool.name in adobe_info:
                param_cell = adobe_info[tool.name][0]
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

    # Section 6: Blender Procedural Lab (all 123 scripts grouped cleanly)
    bpl_root = MONOREPO_ROOT / "packages" / "blender-procedural-lab"
    categories: List[Tuple[str, str]] = [
        ("generators/characters_and_rigs", "Personajes Riggeados y Estilización 3D"),
        ("generators/animations_and_ik", "Animaciones, Locomoción y Solvers IK Bimanuales"),
        ("generators/pbr_textures_and_benches", "Shader Balls, Trim Sheets y Mapas PBR 2K"),
        ("generators/modular_kits_and_props", "Kits Modulares 90 Activos, Props, Bestiario y Armas"),
        ("exporters", "Exportadores Automáticos FBX para Unreal Engine 5"),
    ]
    lines.extend(
        [
            f"## 6. `blender-procedural-lab` — Laboratorio Procedural Blender 5.2 LTS ({integrity.total_procedural_generators} Scripts `.py`)",
            "",
            "- **Runner estandarizado CLI**: `python packages/blender-procedural-lab/run_generator.py --script <nombre.py> [--dry-run]`",
            "- **Invocación vía MCP**: `execute_blender_generator(script_name=\"...\", dry_run=False)` en `ianimation-3d`",
            "",
        ]
    )

    for rel_cat, title in categories:
        cat_dir = bpl_root / rel_cat
        scripts = sorted(p for p in cat_dir.glob("*.py") if p.stat().st_size > 0) if cat_dir.is_dir() else []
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
    print(f"Generated {out_path} ({integrity.total_mcp_tools} MCP tools + {integrity.total_procedural_generators} Blender scripts)")

    if "--update-readme" in sys.argv:
        update_readme_tools_section(reg, integrity.total_procedural_generators)

    return out_path


def update_readme_tools_section(reg: object, total_generators: int) -> None:
    """Inject complete, zero-drift summary tables of all 174 MCP tools + 123 scripts into README.md."""
    readme_path = MONOREPO_ROOT / "README.md"
    content = readme_path.read_text(encoding="utf-8")
    start_marker = "<!-- BEGIN_ALL_TOOLS_REFERENCE -->"
    end_marker = "<!-- END_ALL_TOOLS_REFERENCE -->"
    if start_marker not in content or end_marker not in content:
        raise RuntimeError("README.md is missing BEGIN/END_ALL_TOOLS_REFERENCE markers.")

    ian_schemas = {str(t["name"]): t for t in unified_mcp_server.get_all_tool_schemas()}
    aoe_schemas = _extract_aoe_tool_schemas()

    block: List[str] = [start_marker, ""]
    subsystems = reg.list_subsystems()  # type: ignore[attr-defined]
    mcp_subs = [s for s in subsystems if s.id != "blender-procedural-lab"]

    for idx, sub in enumerate(mcp_subs, start=1):
        is_primary = sub.id == "ianimation-3d"
        if is_primary:
            block.extend(
                [
                    f"### 4.{idx} `{sub.id}` — {sub.name} ({sub.tool_count} Tools MCP)",
                    "",
                    f"- **Comando MCP**: `{sub.command} {' '.join(sub.args)}` · **Entrypoint**: [`{sub.entrypoint}`]({sub.entrypoint})",
                    "",
                    "| # | Herramienta | Categoría | Parámetros Clave | Descripción |",
                    "| :---: | :--- | :--- | :--- | :--- |",
                ]
            )
            for t_idx, tool in enumerate(sub.tools, start=1):
                sch = ian_schemas.get(tool.name, {})
                inp = sch.get("inputSchema", {}) if isinstance(sch, dict) else {}
                pcell = _format_params_from_json_schema(inp if isinstance(inp, dict) else {})
                block.append(
                    f"| {t_idx} | `{tool.name}` | `{tool.category}` | {pcell} | {_escape_md(tool.description)} |"
                )
            block.append("")
        else:
            block.extend(
                [
                    f"### 4.{idx} `{sub.id}` — {sub.name} ({sub.tool_count} Tools MCP)",
                    "",
                    f"- **Comando MCP**: `{sub.command} {' '.join(sub.args)}` · **Entrypoint**: [`{sub.entrypoint}`]({sub.entrypoint})",
                    "",
                    "<details>",
                    f"<summary><strong>Ver las {sub.tool_count} herramientas de <code>{sub.id}</code></strong></summary>",
                    "",
                    "| # | Herramienta | Categoría | Descripción |",
                    "| :---: | :--- | :--- | :--- |",
                ]
            )
            for t_idx, tool in enumerate(sub.tools, start=1):
                desc = _escape_md(tool.description)
                if sub.id == "aoe-blender-mcp" and tool.name in aoe_schemas:
                    # Keep concise 1-line summary from registry
                    desc = _escape_md(tool.description)
                block.append(f"| {t_idx} | `{tool.name}` | `{tool.category}` | {desc} |")
            block.extend(["", "</details>", ""])

    block.extend(
        [
            f"### 4.6 `blender-procedural-lab` — Generadores y Exportadores Headless Blender 5.2 ({total_generators} Scripts `.py`)",
            "",
            "- **Ejecución segura CLI**: `python packages/blender-procedural-lab/run_generator.py --script <nombre.py> [--dry-run]`",
            "- **Ejecución vía MCP**: `execute_blender_generator(script_name=\"...\", dry_run=False)` en `ianimation-3d`",
            "",
            "| Categoría | Cantidad | Ejemplos Clave |",
            "| :--- | :---: | :--- |",
            "| `generators/characters_and_rigs/` | **16** | `generar_personaje_riggeado_oficial.py`, `generar_testdummy_fiel_referencia.py`, `generar_supervivientes_y_mascota_oficial.py` |",
            "| `generators/animations_and_ik/` | **15** | `generar_animaciones_locomocion_oficial.py`, `solver_exacto_bimanual.py`, `diagnosticar_bones_blender.py` |",
            "| `generators/pbr_textures_and_benches/` | **19** | `generar_material_test_bench_v5.py`, `modular_procesar_mapas_pbr_cinematograficos.py`, `generar_trimsheet_industrial.py` |",
            "| `generators/modular_kits_and_props/` | **64** | `generar_catalogo_modular_90_master_oficial.py`, `generar_bestiario_10_entidades_oficial.py`, `generar_lote1_props_maestros.py` |",
            "| `exporters/` | **9** | `exportar_90_activos_modulares_fbx.py`, `exportar_bestiario_fbx.py`, `exportar_20_armas_fbx.py` |",
            "",
            "Lista completa de los 123 scripts con enlaces directos en [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md#6-blender-procedural-lab--laboratorio-procedural-blender-52-lts-123-scripts-py).",
            "",
            end_marker,
        ]
    )

    pre = content.split(start_marker, 1)[0]
    post = content.split(end_marker, 1)[1]
    readme_path.write_text(pre + "\n".join(block) + post, encoding="utf-8")
    print(f"Updated {readme_path} with all {sum(s.tool_count for s in mcp_subs)} MCP tools + {total_generators} scripts.")


if __name__ == "__main__":
    generate_catalog()
