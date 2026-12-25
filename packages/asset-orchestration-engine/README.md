# `@ianimation/asset-orchestration-engine` (`aoe-blender-mcp` / AOE + UAF v1.0.0)

Motor industrial autónomo y determinista de **Orquestación de Activos 3D, Compilación de Intenciones, Universal Asset Factory (UAF), Diseño de Niveles Procedurales (WFC 2D/3D), Terrenos Macro con Erosión Hidráulica (`.r16`), IA Cognitiva GOAP para NPCs y Puente Blender MCP** (Hunyuan3D, Hyper3D Rodin, PolyHaven, Sketchfab).

> Migrado de `E:\AssetOrchestrationEngine` filtrando archivos vacíos (`gen_script.py`, 0 bytes) y excluyendo archivos comprimidos pesados (`AssetOrchestrationEngine.rar`, 42.6 MB) y carpetas de salida temporal (`Saved/`, `output/`, `dist/`). Ver [`../INGESTION_MANIFEST.json`](../INGESTION_MANIFEST.json).

---

## Arquitectura del Subsistema

| Directorio | Contenido y Capacidades Principales |
| :--- | :--- |
| [`src/`](src/) | **Core AOE (Fases F1–F80)**: `ProductionOrchestrator` (19 etapas), compilador determinista de intenciones a mallas/PBR, optimizador de estrategia/polígonos, crítico visual/geométrico y auto-reparación booleana/manifold. |
| [`src/uaf/`](src/uaf/) | **Universal Asset Factory (UAF-81.0 a UAF-81.92)**: `procedural_level` (WFC 2D/3D, Lock-and-Key, Mission DAG, AI Pacing Director), `macro_landscape` (erosión hidráulica/térmica, biomas Whittaker, splines, `.r16` 16-bit para UE5), `multi_agent_npc` (GOAP $A^*$, tácticas de escuadrón Bounding Overwatch/Flanking, StateTree UE5), `character_assembly`, `modular_world` y `natural_ecosystem`. |
| [`mcp/blender/`](mcp/blender/) | Addon y servidor socket **Blender MCP** ([`blender_mcp_addon.py`](mcp/blender/blender_mcp_addon.py)) + **22 esquemas JSON Schema** ([`mcp/blender/schemas/`](mcp/blender/schemas/)) para control live de Blender, Hunyuan3D, Hyper3D Rodin, PolyHaven y Sketchfab. |
| [`scripts/`](scripts/) | Generadores 3D standalone en Blender, diagnósticos de topología y runners de producción. |
| [`ue5_plugin/`](ue5_plugin/) | Plugin e ingestión portable desacoplada para Unreal Engine 5 (`UAF-81.89`). |
| [`docs/`](docs/) | **110+ documentos y especificaciones**: [`INDICE-CONOCIMIENTO.md`](docs/INDICE-CONOCIMIENTO.md), [`AI-AGENT-OPERATIONAL-GUIDE.md`](docs/AI-AGENT-OPERATIONAL-GUIDE.md), [`UAF-NEXTGEN-ARCHITECTURE-GUIDE.md`](docs/UAF-NEXTGEN-ARCHITECTURE-GUIDE.md), [`UE5-PORTABLE-WORKFLOW-GUIDE.md`](docs/UE5-PORTABLE-WORKFLOW-GUIDE.md) y [`DARX-PRODUCTION-CASE-STUDY.md`](docs/DARX-PRODUCTION-CASE-STUDY.md). |
| [`tests/`](tests/) | Suite masiva de pruebas unitarias y de aceptación (`F1–F80` + `UAF-81.*`). |

---

## 6 Herramientas MCP Consolidadas (`aoe-blender-mcp` v2.0 — Servidor JSON-RPC 2.0 `mcp/server.py`)

1. **`blender_live`** (`action`: `bridge_health`, `scene_info`, `object_info`, `execute_code`, `viewport_screenshot`, `set_texture`) — Control en vivo sobre el socket TCP del addon Blender MCP (`localhost:9876`).
2. **`blender_ai_3d_gen`** (`provider`: `hunyuan3d` | `rodin`; `action`: `status`, `generate`, `poll`, `import`, **`generate_and_import`**) — Generación 3D neural con ciclo atómico opcional de polling automático + importación directa a Blender.
3. **`blender_asset_library`** (`source`: `polyhaven` | `sketchfab`; `action`: `status`, `categories`, `search`, `preview`, `download`) — Búsqueda, previsualización y descarga/importación CC0 HDRI, PBR y modelos 3D.
4. **`aoe_generate_terrain`** — Generador offline headless UAF de macro-terrenos con erosión hidráulica/térmica, biomas Whittaker, 5 weightmaps `.r8` y heightmap binario 16-bit `.r16` para UE5.
5. **`aoe_generate_wfc_level`** — Solver offline headless UAF 2D Wave Function Collapse para interiores modulares Sci-Fi exportando manifiesto JSON para UE5.
6. **`aoe_inspect_modules`** — Inspección de los paquetes Python Core AOE (`F1–F80`) y Universal Asset Factory (`UAF-81.*`).

---

## Ejecución Rápida e Imports desde Python

```powershell
# Arrancar servidor MCP JSON-RPC 2.0 sobre stdio (6 tools consolidadas)
C:\Python314\python.exe packages\asset-orchestration-engine\mcp\server.py

# Listar esquemas JSON de las 6 tools consolidadas
C:\Python314\python.exe packages\asset-orchestration-engine\mcp\server.py --list-tools
```

Para importar tanto el núcleo `src.production_orchestration` como los módulos de la Universal Asset Factory (`src.uaf.landscape`, `src.uaf.level_design`, `src.uaf.universal_ai`, `src.uaf.macro_orchestrator`), añade la raíz del paquete y su subcarpeta `src/` al `PYTHONPATH`:

```python
import sys
from pathlib import Path

aoe_root = Path("packages/asset-orchestration-engine").resolve()
sys.path.insert(0, str(aoe_root))
sys.path.insert(1, str(aoe_root / "src"))

from src.uaf.landscape import Heightfield2D, MacroTerrainGenerator, HydraulicErosionSimulator, UE5LandscapeExporter
from src.uaf.level_design import WaveFunctionCollapse2D, create_scifi_interior_catalog_2d
```

```powershell
# Ejecutar runner de pruebas del motor AOE
C:\Python314\python.exe packages\asset-orchestration-engine\runner.py

# Ejecutar generador showcase Sector 7 (Terreno .r16 + Nivel WFC 7x7 + Radar)
C:\Python314\python.exe scripts\produce_showcase_aoe_world.py
```
