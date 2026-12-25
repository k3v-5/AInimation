# AGENTS.md — Manual Operativo Maestro del Monorepo `IANIMATION` para Agentes de IA

> **Propósito**: Este documento es la guía de entrada principal para cualquier modelo de lenguaje o agente autónomo (Antigravity, Claude Code, Cursor, Gemini CLI) que opere sobre el monorepo unificado **`IANIMATION`**. Define la anatomía exacta de los **6 subsistemas unificados**, la matriz de enrutamiento de intenciones, los comandos de ejecución y las reglas inquebrantables de ingeniería y calidad visual.

---

## 1. Mapa del Monorepo Unificado

El repositorio consolida **6 dominios especializados** bajo una estructura modular estandarizada, conectando **40 herramientas MCP consolidadas** (en **5 servidores MCP JSON-RPC 2.0 stdio**, cero flags `--legacy-tools`) y **83 scripts canónicos procedurales 3D/PBR en Blender 5.2 LTS** (`40` borradores antiguos archivados en `archive/`):

| Paquete (`packages/`) | ID MCP / Motor | Runtime | Capacidad Principal | Documentación Propia |
| :--- | :--- | :--- | :--- | :--- |
| [`packages/3d-ai-engine/`](packages/3d-ai-engine/) *(enlace a [`backend/`](backend/) y [`scripts/`](scripts/))* | `ianimation-3d` | Python >=3.10 + Blender 5.2 + UE5 | Pipeline 3D AI-First (Image-to-3D multi-proveedor, Quad Remeshing, PBR Baking, Two-Bone IK, Isometría Rígida $SE(3)$, Unreal Engine 5 Remote Control/MRQ, UI Tauri v2, `monorepo_inspect` y `execute_blender_generator`). **8 tools MCP**. | [`packages/3d-ai-engine/README.md`](packages/3d-ai-engine/README.md) |
| [`packages/adobe-suite/`](packages/adobe-suite/) | `adobe-animation-mcp` | Node.js / TypeScript | Animación 2D profesional: Rigging `.psd` Character Animator (14 visemas, Head Turner, Walk, Física Dangle/Draggable/Fixed, Puppet Doctor), Illustrator vectorial, TTS 48kHz Lip-Sync y staging 2.5D. **8 tools MCP**. | [`packages/adobe-suite/README.md`](packages/adobe-suite/README.md) |
| [`packages/motion-vfx/`](packages/motion-vfx/) | `after-effects-motion-engine` | Node.js / TypeScript | Motion Graphics, VFX y Editorial para After Effects: IR versionado, puente vivo AE, óptica, temporal/speed-ramps, emulación fílmica Kodak, ritmo, tipografía cinética brutalista, Snorricam, fotónica/FLIR, mixed-media, vlog y data-viz. **12 tools MCP**. | [`packages/motion-vfx/README.md`](packages/motion-vfx/README.md) |
| [`packages/stick-animator/`](packages/stick-animator/) | `stykanimate-mcp` | Node.js >=20 + Códec Python | Animación 2D rápida headless de figuras articuladas (*stick figures*) con Cinemática Inversa (IK), timeline por keyframes, soporte `.styk`/`.piv`/`.stk`, HTML5 Canvas y MP4. **6 tools MCP**. | [`packages/stick-animator/README.md`](packages/stick-animator/README.md) |
| [`packages/blender-procedural-lab/`](packages/blender-procedural-lab/) | `blender-procedural-lab` | Blender 5.2 LTS (`run_generator.py` / `--factory-startup -b -P`) | Laboratorio masivo de generación 3D procedural: personajes riggeados, solvers IK bimanuales, Material Test Bench Pro V5, Trim Sheets 2K, 90 activos modulares, 50 props, bestiario 3D, 20 armas y exportadores FBX UE5. **83 scripts canónicos `.py`** invocables vía `execute_blender_generator`. | [`packages/blender-procedural-lab/README.md`](packages/blender-procedural-lab/README.md) |
| [`packages/asset-orchestration-engine/`](packages/asset-orchestration-engine/) | `aoe-blender-mcp` | Python >=3.10 + MCP JSON-RPC 2.0 + Blender MCP + UE5 | Asset Orchestration Engine (Fases F1–F80) + Universal Asset Factory (`UAF-81.0–81.92`): puente live Blender, Hunyuan3D/Rodin con `generate_and_import` atómico, PolyHaven/Sketchfab + generación offline de terrenos `.r16` y niveles WFC. **6 tools MCP**. | [`packages/asset-orchestration-engine/README.md`](packages/asset-orchestration-engine/README.md) |

> **Nota de Auditoría e Integridad**: Ver el reporte generado por el pipeline de ingestión en [`packages/INGESTION_MANIFEST.json`](packages/INGESTION_MANIFEST.json). Todos los paquetes han sido filtrados para garantizar **0 archivos vacíos o corruptos** dentro de `packages/` y `backend/`.

---

## 2. Matriz de Enrutamiento de Intenciones (*Intent-to-Engine Routing*)

Antes de escribir código o invocar herramientas, el agente **debe** seleccionar el subsistema correcto usando esta matriz:

| Si el usuario pide... | Motor / Paquete Destino | Herramientas / Entrypoints Clave |
| :--- | :--- | :--- |
| Convertir un concept art o imagen en un personaje/prop **3D volumétrico** riggeado y animarlo en Blender o Unreal Engine 5 | `ianimation-3d` ([`backend/`](backend/) + [`scripts/`](scripts/)) | `image_to_3d`, `auto_rig`, `build_scene`, `render_video`, [`scripts/build_clean_watertight_ragdoll.py`](scripts/build_clean_watertight_ragdoll.py) |
| Crear una marioneta 2D `.psd` riggeada para **Adobe Character Animator** con lip-sync, visemas y voz neural 48kHz | `adobe-animation-mcp` ([`packages/adobe-suite/`](packages/adobe-suite/)) | `adobe_puppet_build`, `adobe_puppet_doctor`, `adobe_voice_lipsync`, `adobe_pipeline_produce` |
| Vectorizar bocetos o rebanar capas en **Adobe Illustrator** para rigging 2D | `adobe-animation-mcp` ([`packages/adobe-suite/`](packages/adobe-suite/)) | `adobe_illustrator` (`trace_sketch`, `auto_rig_slice`, `export_package`) |
| Editar video, crear **Motion Graphics**, tipografía cinética brutalista, VFX óptico/fílmico, beat-sync o Data-Viz en **After Effects** | `after-effects-motion-engine` ([`packages/motion-vfx/`](packages/motion-vfx/)) | `ae_video_orchestrate`, `ae_vlog_pipeline`, `ae_dataviz`, `ae_vfx_film_rhythm_type`, `ae_vfx_optics_temporal`, `ae_live_bridge` |
| Prototipar coreografías de acción o animaciones 2D ligeras con **stick figures + IK** sin GPU | `stykanimate-mcp` ([`packages/stick-animator/`](packages/stick-animator/)) | `styk_project`, `styk_figure`, `styk_pose`, `styk_timeline`, [`packages/stick-animator/cli/render_mp4.py`](packages/stick-animator/cli/render_mp4.py) |
| Generar proceduralmente **texturas PBR 2K, shader balls, kits modulares 3D, bestiario o props** en Blender 5.2 | `blender-procedural-lab` ([`packages/blender-procedural-lab/`](packages/blender-procedural-lab/)) | `execute_blender_generator(action="list"\|"dry_run"\|"run")`, `generar_material_test_bench_v5.py`, `generar_catalogo_modular_90_master_oficial.py` |
| Compilar intenciones 3D deterministas, niveles **WFC 2D/3D**, terrenos **`.r16` con erosión hidráulica**, o usar **Hunyuan3D / Rodin / PolyHaven / Sketchfab** en Blender | `aoe-blender-mcp` ([`packages/asset-orchestration-engine/`](packages/asset-orchestration-engine/)) | `aoe_generate_terrain`, `aoe_generate_wfc_level`, `blender_live`, `blender_ai_3d_gen`, `blender_asset_library` |
| Descubrir herramientas, inspeccionar esquemas, verificar salud de runtimes o lanzar generadores Blender vía MCP | `backend.mcp.unified_registry` / `ianimation-3d` | `monorepo_inspect(action="health"\|"subsystems"\|"search"\|"describe")`, `execute_blender_generator()` |

---

## 3. Reglas Inquebrantables para Agentes de IA

Las siguientes normas combinan [`GEMINI.md`](GEMINI.md) y los estándares específicos heredados de cada motor:

1. **Principio 3D-First Inviolable ([`GEMINI.md`](GEMINI.md) §7)**: En tareas de animación de imágenes con `ianimation-3d`, queda prohibido animar imágenes como recortes 2D planos o filtros de malla 2D. Todo activo debe tener profundidad $Z(x,y)$, normales PBR y malla estándar glTF/GLB/OBJ. Accesorios rígidos (casco, rostro de muñeco, hacha, armas) deben mantener **isometría rígida $SE(3)$** ($\sigma^2 < 10^{-10}$).
2. **Estándar Visual de Motion Graphics ([`packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md`](packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md))**: Al generar composiciones de After Effects, aplicar **Editorial Poster / TIME Style** (tipografía ultra-bold condensada estirada verticalmente 120%-150%, carmesí `#FF1424` + blanco puro, `CENTER_JUSTIFY`, tracking negativo y `comp.motionBlur = true`). Prohibidas las fuentes Serif genéricas tipo `Times New Roman`.
3. **Tipado Estricto 100% (Zero-Any) y Validación en Fronteras ([`GEMINI.md`](GEMINI.md) §2-3)**: Todo código nuevo en Python debe usar tipado explícito y `StrictBaseModel` (Pydantic v2); todo TypeScript debe usar `strict: true` y esquemas `zod` sin `any`. Mitigar siempre *path traversal* confinando rutas al directorio permitido.
4. **Verificación Empírica y Cero Falsos Positivos ([`GEMINI.md`](GEMINI.md) §6)**:
   - Nunca modificar o relajar aserciones de tests para ocultar fallos.
   - Nunca dar por terminada una tarea visual sin inspeccionar los renders/frames reales con `read_file`.
   - Verificar deformaciones reales evaluando el *depsgraph* de Blender (`evaluated_get(depsgraph)`).
5. **Protocolo de Relevo Continuo ([`GEMINI.md`](GEMINI.md) §5)**: Mantener sincronizado [`PROJECT_STATUS.md`](PROJECT_STATUS.md) tras cada hito relevante.

---

## 4. Descubrimiento Programático y Servidores MCP

### Configuración Lista para Clientes MCP
El archivo [`mcp_servers.config.json`](mcp_servers.config.json) en la raíz contiene los 5 servidores MCP listos para conectar (`ianimation-3d`, `adobe-animation-mcp`, `after-effects-motion-engine`, `stykanimate-mcp`, `aoe-blender-mcp`).

### Consultas en Python desde el Orquestador

```python
from backend.mcp.tools import monorepo_inspect

integrity = monorepo_inspect(action="subsystems")
assert integrity.is_valid

# Buscar herramientas consolidadas por capacidad o dominio
adobe_visemes = monorepo_inspect(action="search", query="viseme", domain="adobe_2d_suite")
ae_optics = monorepo_inspect(action="search", query="dolly", domain="after_effects_vfx")
```

---

## 5. Comandos Estándar de Desarrollo y Verificación

```powershell
# 1. Suite completa del Gateway Unificado y Visual 3D Integrity (Python 3.14)
C:\Python314\python.exe -m pytest tests/backend/test_unified_registry.py tests/backend/test_fastmcp_server.py tests/backend/test_animation_visual_integrity.py tests/backend/test_modular_articulation.py -v

# 2. Validar todo el paquete stykanimate-mcp (Node >= 20)
node --test packages/stick-animator/stykanimate-mcp/test/*.test.mjs

# 3. Instalar dependencias y compilar los paquetes TypeScript (requiere npm install por paquete)
cd packages/adobe-suite && npm install && npm run build && npm test
cd packages/motion-vfx && npm install && npm run build && npm test

# 4. Ejecutar un generador headless en Blender 5.2 LTS
E:\Blender\blender.exe --factory-startup -b -P scripts/build_clean_watertight_ragdoll.py
```

---

## 6. Índice Documental Complementario

- Arquitectura unificada e interoperabilidad: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md)
- Catálogo auto-generado de las 40 herramientas MCP consolidadas y 83 scripts canónicos: [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md)
- Auditoría de estandarización y mejoras de herramientas: [`docs/TOOL_IMPROVEMENTS_AUDIT.md`](docs/TOOL_IMPROVEMENTS_AUDIT.md)
- Recetas paso a paso multi-motor para IA: [`docs/WORKFLOW_RECIPES.md`](docs/WORKFLOW_RECIPES.md)
- Estado histórico y relevo: [`PROJECT_STATUS.md`](PROJECT_STATUS.md)
