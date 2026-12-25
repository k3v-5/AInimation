# IANIMATION — Monorepo Maestro Unificado de Animación 3D/2D, Render, Mundos Procedurales y VFX para IA

> **Manual para Agentes de IA**: [`AGENTS.md`](AGENTS.md) · **Arquitectura**: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · **Catálogo Completo (40 Tools MCP Consolidadas + 83 Scripts Canónicos Blender)**: [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md) · **Auditoría y Mejoras**: [`docs/TOOL_IMPROVEMENTS_AUDIT.md`](docs/TOOL_IMPROVEMENTS_AUDIT.md) · **Recetas Multi-Motor**: [`docs/WORKFLOW_RECIPES.md`](docs/WORKFLOW_RECIPES.md) · **Configuración MCP**: [`mcp_servers.config.json`](mcp_servers.config.json)

**`IANIMATION`** es una plataforma unificada de producción audiovisual, animación 3D/2D, generación de mundos procedurales y post-producción VFX diseñada bajo **Clean Architecture + SOLID** para ser operada tanto por ingenieros humanos como de forma autónoma por agentes de IA (Antigravity, Claude Code, Cursor, Gemini CLI) mediante **Model Context Protocol (MCP JSON-RPC 2.0 sobre stdio)**.

Consolida **6 subsistemas especializados** en un solo repositorio estandarizado (`6,217+` archivos validados con **0 archivos corruptos**), conectando **5 servidores MCP ejecutables con 40 herramientas MCP consolidadas de alto nivel** (reducidas en **−77%** desde 174 tools fragmentadas, sin flags `--legacy-tools` y conservando el 100% de las capacidades mediante esquemas estrictos `action`/`mode`/`provider`) y **83 generadores/exportadores canónicos para Blender 5.2 LTS** (`40` borradores obsoletos archivados en `archive/`).

![Showcase 6 Motores — Cross-Dimension Rescue](outputs/showcase_monorepo/showcase_4acts_contact_sheet.png)

---

## 1. Mapa de los 6 Subsistemas Unificados (`packages/` + Core Raíz)

| # | Subsistema (`packages/`) | ID MCP / Motor | Runtime | Capacidad Principal | Herramientas / Scripts | Documentación |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **1** | [`packages/3d-ai-engine/`](packages/3d-ai-engine/) *(enlace a [`backend/`](backend/), [`scripts/`](scripts/), [`src/`](src/), [`src-tauri/`](src-tauri/))* | `ianimation-3d` | Python >=3.10 · Blender 5.2 · UE5 · Tauri v2 | Orquestador 3D AI-First: Image-to-3D multi-proveedor, Quad Remeshing, PBR Baking, Two-Bone IK, isometría rígida $SE(3)$ ($\sigma^2 < 10^{-10}$), Remote Control/MRQ de UE5, UI React/Three.js + gateway unificado (`monorepo_inspect` y `execute_blender_generator`). | **8 tools MCP** | [`README.md`](packages/3d-ai-engine/README.md) |
| **2** | [`packages/adobe-suite/`](packages/adobe-suite/) | `adobe-animation-mcp` | Node.js / TypeScript | Producción 2D profesional: rigging headless `.psd` para **Adobe Character Animator** (`+Head`, 14 visemas, Head Turner 3/5 ángulos, física `Dangle`/`Draggable`/`Fixed`, Puppet Doctor 0–100), Illustrator vectorial, TTS 48 kHz lip-sync y staging 2.5D. | **8 tools MCP** | [`README.md`](packages/adobe-suite/README.md) |
| **3** | [`packages/motion-vfx/`](packages/motion-vfx/) | `after-effects-motion-engine` | Node.js / TypeScript | Plataforma **After Effects** v2.0 consolidada: IR canónico con revisiones inmutables, puente vivo AE, óptica (Dolly Zoom, Fisheye, Snap Zooms), speed-ramps, emulación fílmica Kodak, tipografía brutalista TIME Style, Snorricam, fotónica/FLIR, mixed-media, vlog autónomo 22 fases y Data-Viz. | **12 tools MCP** | [`README.md`](packages/motion-vfx/README.md) |
| **4** | [`packages/stick-animator/`](packages/stick-animator/) | `stykanimate-mcp` | Node.js >=20 + Códec Python | Motor headless de animación 2D de figuras articuladas (*stick figures*) con Cinemática Inversa (IK), timeline por keyframes, lectura/escritura `.styk`/`.stkz`/`.stykmov`/`.piv`/`.stk`, transporte dual `stdio`/`http` y exportadores HTML5/MP4. | **6 tools MCP** | [`README.md`](packages/stick-animator/README.md) |
| **5** | [`packages/asset-orchestration-engine/`](packages/asset-orchestration-engine/) | `aoe-blender-mcp` | Python >=3.10 · MCP JSON-RPC 2.0 · Blender MCP · UE5 | **Asset Orchestration Engine (Fases F1–F80)** + **Universal Asset Factory (`UAF-81.0–81.92`)**: puente live Blender, generación 3D Hunyuan3D/Rodin con `generate_and_import` atómico, librerías PolyHaven/Sketchfab y generación headless offline de terrenos `.r16` y niveles WFC. | **6 tools MCP** | [`README.md`](packages/asset-orchestration-engine/README.md) |
| **6** | [`packages/blender-procedural-lab/`](packages/blender-procedural-lab/) | `blender-procedural-lab` | Blender 5.2 LTS (`run_generator.py`) | Laboratorio masivo de síntesis 3D y PBR headless: personajes riggeados, solvers IK bimanuales, Material Test Bench Shader Balls Pro V5, Trim Sheets 2K, 90 activos modulares, 50 props maestros, bestiario 3D, 20 armas y exportadores FBX UE5 (`40` borradores obsoletos en `archive/`). | **83 scripts `.py`** | [`README.md`](packages/blender-procedural-lab/README.md) |

---

## 2. Arquitectura Global e Interoperabilidad

Todos los subsistemas se comunican mediante **formatos de intercambio estándar de la industria** (`.glb`, `.fbx`, `.blend`, `.r16`/`.r8`, `.psd`, `.styk`, `.wav` 48 kHz PCM, `.jsx`, `.mp4` y JSON-RPC 2.0 sobre MCP), evitando acoplamientos rígidos entre Python, Node.js/TypeScript, Blender y Unreal Engine 5:

```mermaid
flowchart TB
    IA["Agente de IA / Cliente MCP\n(Antigravity · Claude · Cursor · Gemini CLI)"]
    UI["App de Escritorio Tauri v2\n(React 18 + Three.js Viewport3D + Timeline)"]
    GW["Gateway Unificado y Registro\nbackend/mcp/unified_registry.py · mcp_servers.config.json"]

    IA -->|"MCP JSON-RPC 2.0 (stdio)"| GW
    UI -->|"IPC / WebSocket / Telemetría"| M1

    subgraph ENGINES["6 Motores Especializados (40 Tools MCP Consolidadas + 83 Scripts Canónicos Blender)"]
        M1["1. ianimation-3d\n8 Tools MCP (Python)"]
        M2["2. adobe-animation-mcp\n8 Tools MCP (Node/TS)"]
        M3["3. after-effects-motion-engine\n12 Tools MCP (Node/TS)"]
        M4["4. stykanimate-mcp\n6 Tools MCP (Node/Py)"]
        M5["5. aoe-blender-mcp\n6 Tools MCP (Python/AOE+UAF)"]
        M6["6. blender-procedural-lab\n83 Scripts Canónicos Blender 5.2"]
    end

    GW --> M1 & M2 & M3 & M4 & M5 & M6

    M6 -->|"Mapas 2K PBR · FBX · Shader Balls"| M1
    M5 -->|"Terrenos .r16 · WFC · Hunyuan3D · Rodin · PolyHaven"| M1
    M1 -->|"GLB/Blend SE(3) · Pases 3D · MP4"| M3
    M2 -->|"Marionetas .psd · WAV 48kHz · Visemas · JSX 2.5D"| M3
    M4 -->|"Pre-viz .styk · Frames IK JSON · MP4"| M3
```

### Estándares de Ingeniería Inquebrantables ([`GEMINI.md`](GEMINI.md) & [`AGENTS.md`](AGENTS.md))
1. **Principio 3D-First e Isometría Rígida $SE(3)$**: Prohibido animar arte conceptual como recortes 2D planos. Todo activo 3D mantiene profundidad real, normales PBR y varianza de distancia entre vértices $\sigma^2 < 10^{-10}$ en partes rígidas (cabeza/casco/hacha) evaluada sobre el *depsgraph* real de Blender 5.2 (`evaluated_get(depsgraph)`).
2. **Estándar Visual Editorial Poster / TIME Style** ([`packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md`](packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md)): Carmesí `#FF1424` + blanco puro `#FAFAFA`, tipografía ultra-bold condensada estirada verticalmente `120%–150%`, `CENTER_JUSTIFY`, `comp.motionBlur = true`, prohibidas fuentes Serif genéricas.
3. **Tipado Estricto 100% y Seguridad en Fronteras**: Pydantic v2 `StrictBaseModel` (Python), TypeScript `strict: true` + Zod, confinamiento estricto contra *path traversal* (`_confine_to_root`) y cero bloques `try/except` silenciosos.
4. **Protocolo MCP JSON-RPC 2.0 Estándar**: Todos los servidores `stdio` escriben diagnósticos exclusivamente a `stderr` y exponen `initialize`, `tools/list` (con `inputSchema` JSON Schema), `tools/call` y `ping`.

---

## 3. Demostración Multi-Motor End-to-End (*"Cross-Dimension Rescue"*)

El repositorio incluye un cortometraje verificable de **12.0 s (`288 frames` @ `24 FPS`, `1280x720`, `120 BPM`)** que ejercita los **6 motores** en un solo pipeline reproducible ([`outputs/showcase_monorepo/`](outputs/showcase_monorepo/)):
- **Acto 1 (`F001–F072`) — `stykanimate-mcp`**: Pre-viz 2D táctico con Two-Bone IK ([`scripts/generate_act1_styk_previz.mjs`](scripts/generate_act1_styk_previz.mjs)) $\to$ `act1_tactical_previz.styk` + match-cut láser hacia 3D.
- **Acto 2 (`F073–F144`) — `blender-procedural-lab` + `ianimation-3d` + `aoe-blender-mcp`**: Corredor PBR 2K Sector 7 ([`scripts/build_showcase_3d_corridor.py`](scripts/build_showcase_3d_corridor.py)), Ragdoll `1.80 m` watertight + `Hero_FireAxe` rígida $SE(3)$ ($\sigma^2 < 10^{-10}$) + terreno binario UE5 `.r16` con erosión hidráulica/térmica y nivel WFC `7x7` (`49` tiles) generados en vivo ([`scripts/produce_showcase_aoe_world.py`](scripts/produce_showcase_aoe_world.py)).
- **Acto 3 (`F145–F216`) — `adobe-animation-mcp`**: Comms PiP 2D de `CMDR. K-9` ([`commander_comms_puppet.psd`](outputs/showcase_monorepo/commander_comms_puppet.psd), 14 visemas `CH_VISEMES`) sincronizado con locución `48 kHz` y subtítulos cinéticos.
- **Acto 4 (`F217–F288`) — `after-effects-motion-engine`**: Snap-zooms reactivos `808`, flares anamórficos, halación Kodak 500T, grano 35 mm, póster TIME Style y script nativo [`cross_dimension_rescue_comp.jsx`](outputs/showcase_monorepo/cross_dimension_rescue_comp.jsx).

---

## 4. Explicación Completa de Todas las Herramientas Consolidadas (40 Tools MCP + 83 Scripts Canónicos)

> El detalle completo con parámetros tipados, obligatoriedad (`*`) y valores por defecto extraídos directamente del código fuente se mantiene sincronizado en **[`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md)** mediante `python scripts/generate_mcp_catalog.py`. Las mejoras aplicadas a cada herramienta se detallan en **[`docs/TOOL_IMPROVEMENTS_AUDIT.md`](docs/TOOL_IMPROVEMENTS_AUDIT.md)**.

<!-- BEGIN_ALL_TOOLS_REFERENCE -->

### 4.1 `ianimation-3d` — IANIMATION 3D AI Orchestrator (8 Tools MCP)

- **Comando MCP**: `python -m backend.main` · **Entrypoint**: [`backend/mcp/server.py`](backend/mcp/server.py)

| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `analyze_audio` | `3d-pipeline` | `audio_path*: string`, `separate_stems: boolean=true`, `tempo_hint: number=null` | Extract musical BPM, rhythm onsets, stems, and beat timestamps from audio. |
| 2 | `image_to_3d` | `3d-pipeline` | `image_path*: string`, `provider: string="auto"`, `texture_resolution: integer=1024`, `output_path: string=null` | Generate a 3D textured mesh (.glb/.obj) with PBR maps via selected AI or volumetric provider. |
| 3 | `auto_rig` | `3d-pipeline` | `mesh_path*: string`, `skeleton_type: string="ue5_mannequin"`, `output_path: string=null`, `engine: string="auto"` | Bind an anatomical skeletal hierarchy (UE5 53-bone, Mixamo 21-bone, Avian, Canine) to a static 3D mesh. |
| 4 | `extract_mocap` | `3d-pipeline` | `video_path*: string`, `target_fps: integer=30`, `output_path: string=null` | Extract 3D skeletal motion capture animation from reference video. |
| 5 | `build_scene` | `3d-pipeline` | `scene_config*: object`, `engine: string(ue5|blender)` | Assemble a 3D scene with lighting and camera targeting Unreal Engine 5 ('ue5') or headless Blender 5.2 ('blender'). |
| 6 | `render_video` | `3d-pipeline` | `scene_path*: string`, `output_path*: string`, `fps: integer=60`, `resolution: string="1920x1080"`, `warmup_frames: integer=15`, `anti_aliasing_samples: integer=8`, `engine: string(auto|ue5|blender)` | Render final MP4 video or still via UE5 MRQ or headless Blender (--factory-startup). |
| 7 | `execute_blender_generator` | `monorepo-gateway` | `action: string(run|dry_run|list)`, `script_name: string=null`, `category: string=null`, `output_dir: string=null`, `extra_args: array=null`, `timeout_seconds: integer=300` | List, dry-run validate, or run canonical procedural Blender scripts in packages/blender-procedural-lab/. |
| 8 | `monorepo_inspect` | `monorepo-gateway` | `action: string(health|subsystems|search|describe)`, `query: string=""`, `domain: string=null`, `tool_name: string=null`, `include_details: boolean=true` | Inspect monorepo health, 6-subsystem integrity, cross-engine tool search, or full tool schema details. |

### 4.2 `adobe-animation-mcp` — Adobe Animation Suite & Character Animator MCP (8 Tools MCP)

- **Comando MCP**: `npx tsx packages/adobe-suite/src/index.ts` · **Entrypoint**: [`packages/adobe-suite/src/index.ts`](packages/adobe-suite/src/index.ts)

| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `adobe_puppet_build` | `character-animator` | `mode*: enum(standard|multi_angle|walk|from_artwork|add_triggers_physics)`, `character_name: string`, `output_path: string`, `psd_path: string`, `image_path: string`, `views: string`, `…` | Build or enrich Character Animator .psd puppets (standard 14 visemes, multi-angle Head Turner, Walk rig, artwork slice, triggers/physics). |
| 2 | `adobe_puppet_doctor` | `character-animator` | `action*: enum(audit|validate|repair)`, `file_path: string`, `input_psd_path: string`, `output_psd_path: string` | Audit (0-100 rigging score), validate compliance, or auto-repair independence/physics tags on .psd/.ai puppets. |
| 3 | `adobe_puppet_session` | `character-animator` | `action*: enum(prepare_take|launch)`, `character_name: string`, `puppet_psd_path: string`, `output_dir: string`, `speech_text: string`, `audio_path: string`, `…` | Bundle complete Character Animator recording takes (48kHz WAV, viseme JSON, trigger sheet, AE JSX) or launch Character Animator. |
| 4 | `adobe_illustrator` | `illustrator-vector` | `action*: enum(create_document|trace_sketch|auto_rig_slice|apply_palette|export_package|execute_jsx)`, `document_name: string`, `width: number`, `height: number`, `image_path: string`, `preset: string`, `…` | Automate Adobe Illustrator vector workflows: create artboards, vectorize sketches, auto-rig slice, harmonize palettes, export .ai/.svg, or run JSX. |
| 5 | `adobe_voice_lipsync` | `neural-audio-lipsync` | `action*: enum(synthesize_speech|calculate_visemes|export_markers|list_voices)`, `text: string`, `output_path: string`, `voice: string`, `voice_name: string`, `emotion_preset: string`, `…` | Synthesize 48kHz standard/expressive neural speech WAV, calculate phoneme/viseme cues, export lip-sync markers (.jsx/.json/.csv), or list voices. |
| 6 | `adobe_25d_stage` | `after-effects-25d` | `action*: enum(generate_manifest|setup_stage|apply_expression|import_puppet|render_comp|batch_render|execute_jsx)`, `scene_name: string`, `manifest_path: string`, `output_manifest_path: string`, `output_script_path: string`, `file_path: string`, `…` | Stage 2D puppets in After Effects 2.5D parallax compositions: manifests, 3D camera rigs, bounce expressions, puppet import, and aerender jobs. |
| 7 | `adobe_pipeline_produce` | `autonomous-pipelines` | `pipeline*: enum(talking_character|social_clip)`, `character_name: string`, `dialogue_text: string`, `project_name: string`, `output_dir: string`, `character_file: string`, `…` | One-click 2D production pipelines: complete talking character (PSD + 48kHz WAV + lip-sync) or 9:16/16:9 social clip package. |
| 8 | `adobe_diagnostics` | `autonomous-pipelines` | `action*: enum(environment|roadmap|preview_base64)`, `file_path: string`, `blend_file: string`, `frame_number: number` | Inspect installed Adobe suite environment, query roadmap status, or encode preview frames as Base64 PNG/JPEG. |

### 4.3 `after-effects-motion-engine` — After Effects Motion Graphics & VFX Engine (12 Tools MCP)

- **Comando MCP**: `npx tsx packages/motion-vfx/src/index.ts` · **Entrypoint**: [`packages/motion-vfx/src/index.ts`](packages/motion-vfx/src/index.ts)

| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `ae_project` | `project-and-orchestration` | `action*: enum(create|open|save|close|status|list_revisions|diff|restore|validate|cancel)`, `payload: object` | Manage persistent versioned After Effects IR projects: create, open, save, close, status, list_revisions, diff, restore, validate, or cancel. |
| 2 | `ae_video_orchestrate` | `project-and-orchestration` | `action*: enum(create_from_script|apply_caption_style|preview_frame|export_jsx)`, `payload: object` | Orchestrate canonical IR video from script, apply viral kinetic caption presets, inspect preview frames, or export After Effects .jsx. |
| 3 | `ae_live_bridge` | `project-and-orchestration` | `action*: enum(run_script|get_results|create_composition|apply_effect|list_presets|set_audio_levels)`, `payload: object` | Control live Adobe After Effects bridge: run scripts, get results, create compositions, apply effects, list .ffx presets, or set audio levels. |
| 4 | `ae_social_clips` | `social-and-vlog` | `action*: enum(transcribe_audio|detect_viral_clips|auto_reframe|package_release)`, `payload: object` | Transcribe local audio phonetically, score top viral 30-60s clips, compute 16:9-to-9:16 dynamic auto-reframe, or package high-CTR releases. |
| 5 | `ae_vlog_pipeline` | `social-and-vlog` | `action*: enum(classify_footage|match_broll|jump_cut_plan|produce|get_status)`, `payload: object` | Execute 22-phase multi-lingual vlog pipeline: classify footage, match B-Roll, generate silence jump-cut plans, produce AE JSX, or check status. |
| 6 | `ae_dataviz` | `editorial-and-compositing` | `action*: enum(parse_dataset|compile|to_jsx)`, `payload: object` | Parse CSV/JSON datasets, compile animated After Effects DataViz specifications, and transpile DataViz IR AST into executable .jsx. |
| 7 | `ae_editorial_qa` | `editorial-and-compositing` | `action*: enum(run_qa|compare_revisions|trim_plan|detect_redundancy)`, `payload: object` | Run Editorial Document v4 QA audits, compare semantic revisions, generate smart trim/best-take plans, or detect dialogue redundancy. |
| 8 | `ae_compositing` | `editorial-and-compositing` | `action*: enum(detect_subjects|text_behind_subject|multi_take_clones)`, `payload: object` | Detect subject contours, assemble 3-layer text-behind-subject depth sandwiches, or composite multi-take single-plate clones. |
| 9 | `ae_vfx_optics_temporal` | `vfx-compilers` | `action*: enum(snap_zooms|fisheye|dolly_zoom|posterize_time|speed_ramp|temporal_plan)`, `payload: object` | Compile optical camera & temporal VFX: snap zooms, vintage fisheye, Vertigo dolly zoom, posterize time, beat-synced C^1 speed ramps, and temporal plans. |
| 10 | `ae_vfx_film_rhythm_type` | `vfx-compilers` | `action*: enum(film_grain_halation|color_grading|film_plan|flash_cuts|blackout_drop|rhythm_plan|brutalist_title|liquid_chrome|typography_plan)`, `payload: object` | Apply Kodak 16mm/35mm grain/halation & auteur grading, flash cuts & blackout vacuum drops, and brutalist TIME-style / liquid chrome kinetic typography. |
| 11 | `ae_vfx_camera_photonics` | `vfx-compilers` | `action*: enum(snorricam|infinite_zoom|spatial_plan|gyro_roll|whip_pan|mechanics_plan|shutter_drag|anamorphic_flare|flir_thermal|photonics_plan)`, `payload: object` | Compile Snorricam body lock, infinite zoom portals, 360-deg gyro rolls, whip-pans, shutter drag echo, anamorphic streak flares, and FLIR thermal vision. |
| 12 | `ae_vfx_mixed_kinetics` | `vfx-compilers` | `action*: enum(manga_impact|speed_lines|sprocket_holes|mixed_media_plan|audio_physics|aspect_breathing|datamosh|stem_kinetics_plan)`, `payload: object` | Compile manga impact frames, procedural anime speed lines, 35mm sprocket holes, 808 sub-bass bounce physics, aspect-ratio breathing, and Y2K datamosh. |

### 4.4 `stykanimate-mcp` — StykAnimate 2D Stick-Figure IK Engine (6 Tools MCP)

- **Comando MCP**: `node packages/stick-animator/stykanimate-mcp/src/index.js` · **Entrypoint**: [`packages/stick-animator/stykanimate-mcp/src/index.js`](packages/stick-animator/stykanimate-mcp/src/index.js)

| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `styk_capabilities` | `capabilities` | *(sin parámetros)* | Report supported formats (.styk, .stkz, .stykmov, .piv, .stk), Python Pivot codec status, and currently open projects. |
| 2 | `styk_project` | `project-and-figures` | `action*: enum(open|close|describe|validate|save|timeline|seek)`, `params: object` | Manage stick-figure project lifecycle: open, close, describe, validate, save, list timeline ticks, or seek playhead. |
| 3 | `styk_figure` | `project-and-figures` | `action*: enum(list|describe|add|duplicate|delete|transform)`, `params: object` | List, describe joint hierarchies, instantiate, duplicate, delete, or transform stick-figure instances across keyframes. |
| 4 | `styk_pose` | `pose-layers-timeline` | `action*: enum(evaluate|set|ik_move|ik_config|reset)`, `params: object` | Evaluate solved FK/IK joint coordinates, set joint angles/root poses, move IK end-effectors, configure IK pins/chains, or reset pose. |
| 5 | `styk_layer_style` | `pose-layers-timeline` | `action*: enum(layer_list|layer_edit|style_set)`, `params: object` | List/create/rename/reorder/delete z-ordered layers and update figure/segment colors, opacity, and stroke thickness. |
| 6 | `styk_timeline` | `pose-layers-timeline` | `action*: enum(keyframe_edit|keyframe_timing|undo|redo)`, `params: object` | Edit keyframes (add/delete/duplicate/reorder), adjust tick timing/FPS/canvas dimensions, and undo/redo edits. |

### 4.5 `aoe-blender-mcp` — Asset Orchestration Engine (AOE) & Universal Asset Factory (6 Tools MCP)

- **Comando MCP**: `python packages/asset-orchestration-engine/mcp/server.py` · **Entrypoint**: [`packages/asset-orchestration-engine/mcp/server.py`](packages/asset-orchestration-engine/mcp/server.py)

| # | Herramienta | Categoría | Parámetros y Acciones | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `blender_live` | `blender-live-and-ai` | `action*: string(bridge_health|scene_info|object_info|execute_code|viewport_screenshot|set_texture)`, `code: string`, `object_name: string`, `texture_id: string`, `max_size: integer=1000`, `host: string="localhost"`, `port: integer=9876`, `timeout_seconds: number=15.0`, `user_prompt: string=""` | Control live Blender TCP bridge (:9876): bridge_health, scene_info, object_info, execute_code, viewport_screenshot, or set_texture. |
| 2 | `blender_ai_3d_gen` | `blender-live-and-ai` | `provider*: string(hunyuan3d|rodin)`, `action*: string(status|generate|poll|import|generate_and_import)`, `text_prompt: string`, `input_image_url: string`, `input_image_urls: array`, `input_image_paths: array`, `bbox_condition: array`, `job_id: string`, `request_id: string`, `subscription_key: string`, `task_uuid: string`, `name: string="Generated_3D_Asset"`, `zip_file_url: string`, `poll_interval_seconds: number=3.0`, `max_wait_seconds: number=180.0`, `user_prompt: string=""` | Generate, poll, and import AI 3D meshes via Tencent Hunyuan3D or Hyper3D Rodin (includes atomic generate_and_import with auto-polling). |
| 3 | `blender_asset_library` | `blender-live-and-ai` | `source*: string(polyhaven|sketchfab)`, `action*: string(status|categories|search|preview|download)`, `asset_type: string(all|hdris|textures|models)`, `categories: string`, `query: string`, `count: integer=20`, `downloadable: boolean=true`, `asset_id: string`, `uid: string`, `resolution: string="1k"`, `file_format: string`, `target_size: number=1.0`, `user_prompt: string=""` | Search, preview, and download-import CC0 HDRIs, PBR textures, and 3D models into Blender from PolyHaven or Sketchfab. |
| 4 | `aoe_generate_terrain` | `uaf-headless-worldgen` | `name: string="AOE_Terrain"`, `width: integer=128`, `height: integer=128`, `seed: integer=42`, `hydraulic_droplets: integer=2500`, `thermal_iterations: integer=6`, `output_dir: string="outputs/aoe_landscapes"` | Generate deterministic offline UAF macro-landscape heightfield with hydraulic/thermal erosion, .r8 climate weightmaps, and UE5 .r16 heightmap. |
| 5 | `aoe_generate_wfc_level` | `uaf-headless-worldgen` | `width: integer=7`, `height: integer=7`, `seed: integer=42`, `tile_size_meters: number=4.0`, `output_path: string="outputs/aoe_levels/wfc_level.json"` | Solve a deterministic offline 2D Wave Function Collapse Sci-Fi interior level grid and export a UE5 level manifest JSON. |
| 6 | `aoe_inspect_modules` | `uaf-headless-worldgen` | `category: string(all|core|uaf)` | Inspect available Core AOE (Phases F1-F80) and Universal Asset Factory (UAF-81.0..81.92) Python modules. |

### 4.6 `blender-procedural-lab` — Generadores y Exportadores Canónicos Blender 5.2 (83 Scripts `.py`)

- **Ejecución segura CLI**: `python packages/blender-procedural-lab/run_generator.py --list` / `--script <nombre.py> [--dry-run]`
- **Ejecución vía MCP**: `execute_blender_generator(action="list"|"dry_run"|"run", script_name="...")` en `ianimation-3d`
- **Higiene del catálogo**: 40 borradores/iteraciones obsoletas (`v1..v10`, `test_*.py`) fueron archivados en [`packages/blender-procedural-lab/archive/`](packages/blender-procedural-lab/archive/README.md).

| Categoría | Cantidad Activa | Ejemplos Canónicos |
| :--- | :---: | :--- |
| `generators/characters_and_rigs/` | **7** | `astra_blender_styling.py`, `buscar_rotacion_upright.py`, `generar_lote3_personajes.py` |
| `generators/animations_and_ik/` | **7** | `diagnosticar_bones_blender.py`, `generar_animaciones_combate_y_transporte_oficial.py`, `generar_animaciones_locomocion_oficial.py` |
| `generators/pbr_textures_and_benches/` | **13** | `componer_showcase_texturas.py`, `generar_material_test_bench_v5.py`, `generar_showcase_oxidados_y_lujo.py` |
| `generators/modular_kits_and_props/` | **47** | `catalogo_modulares_kit1_industrial.py`, `catalogo_modulares_kit2_artdeco.py`, `catalogo_modulares_kit3_plasma.py` |
| `exporters/` | **9** | `export_fixed_props.py`, `exportar_20_armas_fbx.py`, `exportar_30_peligros_fbx.py` |

Lista completa de los 83 scripts canónicos con enlaces directos en [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md).

<!-- END_ALL_TOOLS_REFERENCE -->

---

## 5. Ejemplos de Invocación MCP (JSON-RPC 2.0 sobre `stdio`)

Todos los servidores Python (`ianimation-3d` y `aoe-blender-mcp`) y Node.js (`adobe-animation-mcp`, `after-effects-motion-engine`, `stykanimate-mcp`) responden a llamadas estándar MCP JSON-RPC 2.0:

### 5.1 Inicialización y Descubrimiento de Esquemas (`initialize` + `tools/list`)
```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "ai-agent", "version": "1.0"}}}
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
```

### 5.2 Diagnóstico de Salud del Monorepo (`ianimation-3d` $\to$ `monorepo_inspect`)
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "monorepo_inspect",
    "arguments": {
      "action": "health"
    }
  }
}
```

### 5.3 Generación 3D Volumétrica + Escena Blender (`ianimation-3d`)
```json
{
  "jsonrpc": "2.0",
  "id": 4,
  "method": "tools/call",
  "params": {
    "name": "image_to_3d",
    "arguments": {
      "image_path": "inputs/concept_hero.png",
      "provider": "volumetric_relief",
      "texture_resolution": 2048,
      "output_path": "outputs/meshes/hero.obj"
    }
  }
}
```

### 5.4 Generación Offline de Terreno UE5 `.r16` con Erosión (`aoe-blender-mcp`)
```json
{
  "jsonrpc": "2.0",
  "id": 5,
  "method": "tools/call",
  "params": {
    "name": "aoe_generate_terrain",
    "arguments": {
      "name": "Sector7_Basin",
      "width": 128,
      "height": 128,
      "seed": 7,
      "hydraulic_droplets": 3500,
      "thermal_iterations": 6,
      "output_dir": "outputs/aoe_landscapes"
    }
  }
}
```

---

## 6. Variables de Entorno y Puertos de Red

### Variables de Entorno Clave (`GEMINI.md` §3)

| Variable de Entorno | Tipo | Valor por Defecto | Descripción |
| :--- | :--- | :--- | :--- |
| `BLENDER_BIN` | `string` | Auto-detect (`E:\Blender\blender.exe`) | Ruta explícita al binario de Blender 5.2 LTS. |
| `BLENDER_MCP_HOST` / `BLENDER_MCP_PORT` | `string` / `int` | `localhost` / `9876` | Host y puerto TCP del addon `blender_mcp_addon.py` (`aoe-blender-mcp`). |
| `FAL_KEY` / `TRIPO_API_KEY` / `REPLICATE_API_TOKEN` | `string` | `None` | Claves API opcionales para proveedores 3D/Audio cloud (fallback local automático). |
| `CAS_CACHE_DIR` | `string` | `.cache` | Almacén local direccionable por contenido SHA-256. |
| `UE5_REMOTE_REST_PORT` / `UE5_REMOTE_WS_PORT` | `integer` | `30010` / `30020` | Puertos REST y WebSocket de Unreal Engine 5 Remote Control API. |
| `COMFYUI_HOST` / `COMFYUI_PORT` | `string` / `int` | `127.0.0.1` / `8188` | Instancia headless de ComfyUI para refinamiento neural. |
| `IANIMATION_OUT_DIR` | `string` | `outputs/blender_lab` | Directorio de salida portable inyectado por `run_generator.py`. |
| `FAST_TEST_MODE` | `boolean` | `false` | Activa modo rápido determinista offline para suites CI sin GPU. |

### Puertos de Red por Defecto

| Puerto | Protocolo | Servicio / Subsistema | Rol |
| :---: | :--- | :--- | :--- |
| **`30010`** | HTTP / REST | UE5 Remote Control API | Spawning de actores, cámaras CineCamera y luces Lumen. |
| **`30020`** | WebSocket | UE5 Remote Control WS | Eventos en tiempo real y sincronización de secuencias. |
| **`9876`** | TCP JSON | AOE Blender MCP Addon | Puente interactivo de Blender (`blender_live`, `blender_ai_3d_gen`, `blender_asset_library`). |
| **`7331`** | HTTP | `stykanimate-mcp --transport http` | Endpoint opcional Streamable HTTP local protegido por origen. |
| **`8888`** | WebSocket | UE5 WebRTC Pixel Streaming | Señalización de viewport 3D a 60 FPS hacia el frontend React. |
| **`5173`** | HTTP / WS | Vite Dev Server | Desarrollo frontend React 18 + Three.js. |
| **`8000` / `8001`** | HTTP / WS | FastMCP SSE & Bus de Telemetría | Streaming de progreso y logs estructurados. |
| **`8188`** | HTTP / WS | ComfyUI Headless | Pipelines ControlNet / Wan 2.1. |

---

## 7. Estructura del Monorepo

```text
IANIMATION/
├── AGENTS.md                           # Manual operativo maestro para agentes IA (6 motores)
├── GEMINI.md                           # Reglas inquebrantables de ingeniería, Zero-Any y 3D-First
├── PROJECT_STATUS.md                   # Bitácora viva de relevo (Handover Protocol)
├── mcp_servers.config.json             # Configuración lista para conectar los 5 servidores MCP stdio
├── backend/                            # Motor #1 (ianimation-3d): FastMCP, IA, Blender 5.2, UE5
│   ├── main.py                         # Servidor MCP JSON-RPC 2.0 stdio + CLI (--mode health/schemas/verify)
│   ├── core/                           # StrictBaseModel (Pydantic v2), CAS SHA-256, Telemetría, Config
│   ├── ai/                             # Audio, Image-to-3D, Quad Remesher, PBR Baker, Auto-Rig, IK, SE(3)
│   ├── blender/                        # BlenderAdapter (--factory-startup), rigging y studio_render.py
│   ├── ue5/                            # Remote Control REST/WS, MockServer, Camera, Lighting, MRQ, Companion
│   └── mcp/                            # FastMCPServer (JSON Schema), 8 tools consolidadas y UnifiedAnimationRegistry
├── packages/
│   ├── 3d-ai-engine/                   # Descriptor del núcleo 3D raíz
│   ├── adobe-suite/                    # Motor #2 (adobe-animation-mcp — 8 tools MCP consolidadas)
│   ├── motion-vfx/                     # Motor #3 (after-effects-motion-engine — 12 tools MCP consolidadas)
│   ├── stick-animator/                 # Motor #4 (stykanimate-mcp — 6 tools MCP consolidadas + códec Python)
│   ├── asset-orchestration-engine/     # Motor #5 (aoe-blender-mcp — 6 tools MCP consolidadas + AOE F1–F80 + UAF)
│   ├── blender-procedural-lab/         # Motor #6 (83 generadores canónicos + 40 archivados + run_generator.py)
│   └── INGESTION_MANIFEST.json         # Auditoría de migración (0 archivos corruptos)
├── docs/                               # ARCHITECTURE.md, MCP_CATALOG.md, TOOL_IMPROVEMENTS_AUDIT.md, WORKFLOW_RECIPES.md
├── scripts/                            # Pipelines de producción, showcase 6-motores y generate_mcp_catalog.py
├── src/ & src-tauri/                   # App de escritorio nativa Tauri v2 + React 18 + Three.js
├── outputs/showcase_monorepo/          # Entregables verificados de "Cross-Dimension Rescue"
└── tests/                              # Suites automatizadas (backend, showcase, registro unificado, e2e)
```

---

## 8. Instalación, Diagnóstico y Verificación

```powershell
# 1. Diagnóstico completo del entorno (Python, Node, Blender 5.2, FFmpeg, puentes e integridad)
C:\Python314\python.exe -m backend.main --mode health

# 2. Arrancar servidores MCP JSON-RPC 2.0 en modo stdio (40 tools consolidadas en total)
C:\Python314\python.exe -m backend.main --mode stdio                              # ianimation-3d (8 tools)
C:\Python314\python.exe packages\asset-orchestration-engine\mcp\server.py        # aoe-blender-mcp (6 tools)
node packages\stick-animator\stykanimate-mcp\src\index.js                        # stykanimate-mcp (6 tools)

# 3. Instalar dependencias Node en los paquetes JS/TS antes de ejecutarlos o compilarlos
cd packages\adobe-suite; npm install; npm run build; npm test
cd packages\motion-vfx; npm install; npm run build; npm test
cd packages\stick-animator\stykanimate-mcp; npm install; node --test test\*.test.mjs

# 4. Regenerar catálogo de herramientas y sincronizar README desde el código fuente
C:\Python314\python.exe scripts\generate_mcp_catalog.py --update-readme

# 5. Ejecutar suite principal de verificación (registro 6-motores, FastMCP, showcase, SE(3) y articulación)
C:\Python314\python.exe -m pytest tests/backend/test_unified_registry.py tests/backend/test_fastmcp_server.py tests/backend/test_monorepo_showcase_film.py tests/backend/test_animation_visual_integrity.py tests/backend/test_modular_articulation.py -v

# 6. Ejecutar tests nativos del Asset Orchestration Engine (AOE + UAF)
$env:PYTHONPATH="E:\Disco F\Dev\IANIMATION\packages\asset-orchestration-engine;E:\Disco F\Dev\IANIMATION\packages\asset-orchestration-engine\src"
C:\Python314\python.exe -m pytest packages/asset-orchestration-engine/tests/world/test_erosion.py packages/asset-orchestration-engine/tests/world/test_world_determinism.py -v
```
