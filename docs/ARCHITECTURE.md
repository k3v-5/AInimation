# Arquitectura Unificada del Monorepo `IANIMATION`

> **Versión del Monorepo**: 2.0.0 Consolidado · **Subsistemas**: 6 dominios desacoplados · **Herramientas MCP**: 40 consolidadas (5 servidores MCP JSON-RPC 2.0 stdio, cero `--legacy-tools`) · **Scripts Canónicos Blender**: 83 (`40` borradores obsoletos archivados en `archive/`).

---

## 1. Visión Arquitectónica por Dominios

El monorepo **`IANIMATION`** aplica **Arquitectura Hexagonal + Principios SOLID** para unificar seis motores complementarios de animación, renderizado 3D, orquestación determinista de mundos/activos, post-producción VFX y rigging 2D bajo una sola capa de descubrimiento y contratos estrictos:

```mermaid
flowchart TB
    IA["Agente de IA / Cliente MCP\n(Antigravity · Claude · Cursor)"]
    GUI["Frontend Desktop Tauri v2\n(React 18 + Three.js Viewport3D + Timeline)"]
    REG["Gateway y Registro Unificado\nbackend/mcp/unified_registry.py\nmcp_servers.config.json"]

    IA -->|"MCP stdio / Python"| REG
    GUI -->|"IPC / WebSocket / Telemetry"| P1

    subgraph PACKAGES["6 Subsistemas Especializados"]
        P1["1. ianimation-3d\nbackend/ + packages/3d-ai-engine/\n8 Tools MCP"]
        P2["2. adobe-animation-mcp\npackages/adobe-suite/\n8 Tools MCP"]
        P3["3. after-effects-motion-engine\npackages/motion-vfx/\n12 Tools MCP"]
        P4["4. stykanimate-mcp\npackages/stick-animator/\n6 Tools MCP"]
        P5["5. blender-procedural-lab\npackages/blender-procedural-lab/\n83 Scripts Canónicos Blender 5.2"]
        P6["6. aoe-blender-mcp\npackages/asset-orchestration-engine/\n6 Tools MCP + UAF"]
    end

    REG --> P1
    REG --> P2
    REG --> P3
    REG --> P4
    REG --> P5
    REG --> P6

    P1 -->|"Blender CLI / UE5 RC REST 30010"| R3D["GLB · FBX · Blend · MP4"]
    P5 -->|"FBX · Mapas 2K BaseColor/Normal/ORM"| P1
    P6 -->|"Hunyuan3D · Rodin · WFC · .r16 · GOAP · UE5 Bundle"| P1
    P1 -->|"Pases RGBA / Depth / MP4"| P3
    P2 -->|"PSD Marionetas · WAV 48kHz · JSX 2.5D"| P3
    P4 -->|"Frames JSON · Styk · MP4"| P3
```

---

## 2. Desglose Técnico de Capas y Responsabilidades

### 2.1 Dominio 1: `ianimation-3d` (`backend/` + `packages/3d-ai-engine/`)
Orquestador central escrito en **Python >=3.10 + Pydantic v2** (100% *Zero-Any*).
- **Contratos y Estado ([`backend/core/`](../backend/core/))**: Esquemas de dominio (`StrictBaseModel`), almacenamiento direccionable por contenido (`SHA-256 CAS`), configuración centralizada y bus de telemetría thread-safe/async.
- **Pipelines 3D IA ([`backend/ai/`](../backend/ai/))**:
  - Reconstrucción volumétrica 3D (`image_to_3d.py`, `neural_3d_engine.py`, `volumetric_3d.py`, `defringe.py`).
  - Retopología *Quad Remeshing* y baking PBR High-to-Low Poly (`quad_remesher.py`, `pbr_baker.py`).
  - Rigging anatómico, dinámicas secundarias y cinemática inversa analítica (`auto_rig.py`, `character_dynamics.py`, `advanced_kinematics.py`).
  - Segmentación modular rígida con isometría euclidiana estricta $SE(3)$ ($\sigma^2 < 10^{-10}$, `modular_articulation.py`, `component_decomposer.py`).
- **Adaptadores 3D ([`backend/engines/base.py`](../backend/engines/base.py), [`backend/blender/`](../backend/blender/), [`backend/ue5/`](../backend/ue5/))**: Contratos intercambiables `Base3DEngineAdapter` para **Blender 5.2.0 LTS Headless** y **Unreal Engine 5 Remote Control API / Movie Render Queue**.
- **Planificación y Descubrimiento ([`backend/mcp/`](../backend/mcp/))**: `PlanEngine` (HITL 5 pasos con `build_scene`), `FastMCPServer` (8 tools consolidadas con reflexión de `Literal` a JSON Schema `enum`) y `UnifiedAnimationRegistry`.

### 2.2 Dominio 2: `adobe-animation-mcp` (`packages/adobe-suite/`)
Motor **Node.js / TypeScript** (v5.0.0, **8 herramientas MCP consolidadas**, Zero-Any) orientado a producción de animación 2D y voz sincronizada.
- **Character Animator Rigging (`adobe_puppet_build`, `adobe_puppet_doctor`, `adobe_puppet_session`)**: Síntesis headless de archivos `.psd` estructurados con jerarquía `+Head`, parallax 2.5D, **14 visemas bucales**, Head Turner multi-ángulo (3/5 vistas), etiquetas físicas (`Dangle`, `Draggable`, `Fixed`), disparadores emocionales y *Puppet Doctor* (auditoría 0-100 y auto-reparación).
- **Voz Neural HD y Lip-Sync (`adobe_voice_lipsync`)**: Generación de audio WAV 48kHz 16-bit PCM estándar/expresivo multi-acento y exportación de cues de visemas a JSON, CSV y ExtendScript `.jsx`.
- **Puente Vectorial, 2.5D y Pipelines (`adobe_illustrator`, `adobe_25d_stage`, `adobe_pipeline_produce`, `adobe_diagnostics`)**: Automatización JSX de Adobe Illustrator, escenarios 2.5D con paralaje en After Effects, pipelines autónomos de un clic y previsualización Base64. *(Los duplicados heredados `blender_*` fueron retirados en v2 en favor de `ianimation-3d` y `aoe-blender-mcp`.)*

### 2.3 Dominio 3: `after-effects-motion-engine` (`packages/motion-vfx/`)
Plataforma **Node.js / TypeScript** (v2.0.0 consolidado, **12 herramientas MCP**, 100% Zero-Any) con representación intermedia canónica (IR), persistencia con revisiones inmutables y compilador a ExtendScript (`.jsx`) para Adobe After Effects.
- **Proyecto, Orquestación y Puente Live**: `ae_project` (10 acciones de ciclo de vida y revisiones), `ae_video_orchestrate` (`create_from_script`, `apply_caption_style`, `preview_frame`, `export_jsx`) y `ae_live_bridge` (6 acciones de control directo AE y presets `.ffx`).
- **Social, Vlog Autónomo, Editorial y Compositing**: `ae_social_clips`, `ae_vlog_pipeline` (22 fases), `ae_dataviz`, `ae_editorial_qa` (QA v4 + trimming/redundancia) y `ae_compositing` (`detect_subjects`, `text_behind_subject`, `multi_take_clones`).
- **Compiladores VFX Cinematográficos (29 fases acumuladas en 4 herramientas)**:
  - `ae_vfx_optics_temporal`: `snap_zooms`, `fisheye`, `dolly_zoom`, `posterize_time`, `speed_ramp`, `temporal_plan`.
  - `ae_vfx_film_rhythm_type`: `film_grain_halation`, `color_grading`, `film_plan`, `flash_cuts`, `blackout_drop`, `rhythm_plan`, `brutalist_title`, `liquid_chrome`, `typography_plan`.
  - `ae_vfx_camera_photonics`: `snorricam`, `infinite_zoom`, `spatial_plan`, `gyro_roll`, `whip_pan`, `mechanics_plan`, `shutter_drag`, `anamorphic_flare`, `flir_thermal`, `photonics_plan`.
  - `ae_vfx_mixed_kinetics`: `manga_impact`, `speed_lines`, `sprocket_holes`, `mixed_media_plan`, `audio_physics`, `aspect_breathing`, `datamosh`, `stem_kinetics_plan`.

### 2.4 Dominio 4: `stykanimate-mcp` (`packages/stick-animator/`)
Motor **JavaScript (ESM Node.js >=20) + Códec Python** (v2.0.0, **6 herramientas MCP consolidadas**) completamente headless (cero GPU/navegador requerido).
- Opera sobre el árbol de documento nativo de **StykAnimate** (`.styk`, `.stkz`, `.stykmov`) y convierte bidireccionalmente desde **Pivot Animator** (`.piv`, `.stk`) mediante su códec Python integrado ([`stykanimate-mcp/py/`](../packages/stick-animator/stykanimate-mcp/py/)).
- Expone `styk_capabilities`, `styk_project`, `styk_figure`, `styk_pose` (Cinemática Inversa `ik_move`/`ik_config` + evaluación), `styk_layer_style` y `styk_timeline` (keyframes + historial undo/redo transaccional) junto con scripts CLI en [`cli/`](../packages/stick-animator/cli/) para exportar HTML5 o MP4 (`render_mp4.py`).

### 2.5 Dominio 5: `blender-procedural-lab` (`packages/blender-procedural-lab/`)
Banco de ingeniería 3D y materiales PBR basado en **Blender 5.2 LTS (`bpy` / `bmesh`)** + **PIL/NumPy** (**83 scripts canónicos activos** + `40` borradores obsoletos archivados en `archive/`), ejecutable vía [`run_generator.py`](../packages/blender-procedural-lab/run_generator.py) y la tool MCP `execute_blender_generator(action="list"|"dry_run"|"run")`.
- **Materiales y Texturas ([`generators/pbr_textures_and_benches/`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/))**: Generadores de mapas PBR 2048x2048 (`BaseColor`, `Normal` DirectX/OpenGL y canales empaquetados `ORM` — Occlusion/Roughness/Metallic) y *Material Test Bench Pro V5* con Shader Balls y placa identificadora 3D.
- **Personajes y Solvers IK ([`generators/characters_and_rigs/`](../packages/blender-procedural-lab/generators/characters_and_rigs/), [`generators/animations_and_ik/`](../packages/blender-procedural-lab/generators/animations_and_ik/))**: Generadores A-Pose UE5, riggeo BMesh determinista, ciclos de locomoción/combate 3D y solvers bimanuales.
- **Arquitectura Modular y Catálogos ([`generators/modular_kits_and_props/`](../packages/blender-procedural-lab/generators/modular_kits_and_props/), [`exporters/`](../packages/blender-procedural-lab/exporters/))**: Kit de 90 activos modulares en 5 temáticas, 50 props maestros, bestiario de 10 entidades, arsenal de 20 armas y exportadores por lote a FBX UE5.

### 2.6 Dominio 6: `aoe-blender-mcp` (`packages/asset-orchestration-engine/`)
Motor **Python >=3.10 + MCP JSON-RPC 2.0 + Blender MCP + Unreal Engine 5** (v2.0.0, **6 herramientas MCP consolidadas**) que integra el **Asset Orchestration Engine (Fases F1–F80)** y la **Universal Asset Factory (`UAF-81.0–81.92`)**:
- **Puente Live Blender & IA 3D (`blender_live`, `blender_ai_3d_gen`, `blender_asset_library`)**: Control en vivo de Blender por socket TCP (`:9876`), generación/importación atómica (`generate_and_import` con auto-polling) en **Tencent Hunyuan3D** y **Hyper3D Rodin**, y descarga directa desde **PolyHaven** y **Sketchfab**.
- **Orquestación Headless Offline AOE/UAF (`aoe_generate_terrain`, `aoe_generate_wfc_level`, `aoe_inspect_modules`)**:
  - `macro_landscape` (`UAF-81.91`): Terrenos multi-octava con erosión hidráulica y térmica dual, biomas de Whittaker, 5 weightmaps `.r8` y exportación binaria `.r16` de 16 bits para Unreal Engine 5 Landscape.
  - `procedural_level` (`UAF-81.90`): Wave Function Collapse 2D/3D con fronteras selladas y manifiesto JSON para UE5.
  - `src/production_orchestration` (F1–F80) y `multi_agent_npc` (`UAF-81.92`): Compilador determinista de 19 etapas e IA cognitiva GOAP ($A^*$).

---

## 3. Contratos de Interoperabilidad entre Motores

La cohesión del monorepo descansa en **formatos de intercambio estándar** (evitando acoplamientos internos entre runtimes Python y Node.js):

| Origen | Destino | Artefacto / Formato Estándar de Intercambio |
| :--- | :--- | :--- |
| `blender-procedural-lab` | `ianimation-3d` (UE5 / Blender) | Mallas `.glb` / `.fbx` (con colisiones `UCX_*`), texturas PBR 2K (`_BaseColor`, `_Normal`, `_ORM`) |
| `ianimation-3d` | `after-effects-motion-engine` | Secuencias `.mp4`, pases RGBA/Z-Depth PNG para compositing detrás de sujeto o post-VFX |
| `adobe-animation-mcp` | `after-effects-motion-engine` | Marionetas `.psd` / `.ai`, audio WAV 48kHz 16-bit PCM, `SceneManifest` JSON y scripts `.jsx` |
| `stick-animator` | `after-effects-motion-engine` / `ianimation-3d` | Videos `.mp4`, trazas `frames.json` y referencias de poses IK |
| Todos los paquetes MCP | Agente de IA / Orquestador | JSON sobre protocolo **MCP (stdio)** validado estrictamente con Zod / Pydantic v2 |
