# IANIMATION — Monorepo Maestro Unificado de Animación 3D/2D, Render, Mundos Procedurales y VFX para IA

> **Manual para Agentes de IA**: [`AGENTS.md`](AGENTS.md) · **Arquitectura**: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) · **Catálogo Completo (174 Tools MCP + 123 Scripts Blender)**: [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md) · **Auditoría y Mejoras**: [`docs/TOOL_IMPROVEMENTS_AUDIT.md`](docs/TOOL_IMPROVEMENTS_AUDIT.md) · **Recetas Multi-Motor**: [`docs/WORKFLOW_RECIPES.md`](docs/WORKFLOW_RECIPES.md) · **Configuración MCP**: [`mcp_servers.config.json`](mcp_servers.config.json)

**`IANIMATION`** es una plataforma unificada de producción audiovisual, animación 3D/2D, generación de mundos procedurales y post-producción VFX diseñada bajo **Clean Architecture + SOLID** para ser operada tanto por ingenieros humanos como de forma autónoma por agentes de IA (Antigravity, Claude Code, Cursor, Gemini CLI) mediante **Model Context Protocol (MCP JSON-RPC 2.0 sobre stdio)**.

Consolida **6 subsistemas especializados** en un solo repositorio estandarizado (`6,217+` archivos validados con **0 archivos corruptos**), conectando **5 servidores MCP ejecutables (`174 herramientas MCP`)** y **123 generadores/exportadores procedurales para Blender 5.2 LTS**.

![Showcase 6 Motores — Cross-Dimension Rescue](outputs/showcase_monorepo/showcase_4acts_contact_sheet.png)

---

## 1. Mapa de los 6 Subsistemas Unificados (`packages/` + Core Raíz)

| # | Subsistema (`packages/`) | ID MCP / Motor | Runtime | Capacidad Principal | Herramientas / Scripts | Documentación |
| :---: | :--- | :--- | :--- | :--- | :---: | :--- |
| **1** | [`packages/3d-ai-engine/`](packages/3d-ai-engine/) *(enlace a [`backend/`](backend/), [`scripts/`](scripts/), [`src/`](src/), [`src-tauri/`](src-tauri/))* | `ianimation-3d` | Python >=3.10 · Blender 5.2 · UE5 · Tauri v2 | Orquestador 3D AI-First: Image-to-3D multi-proveedor, Quad Remeshing, PBR Baking, Two-Bone IK, isometría rígida $SE(3)$ ($\sigma^2 < 10^{-10}$), Remote Control/MRQ de UE5, UI React/Three.js + gateway unificado, health check y lanzador Blender. | **12 tools MCP** | [`README.md`](packages/3d-ai-engine/README.md) |
| **2** | [`packages/adobe-suite/`](packages/adobe-suite/) | `adobe-animation-mcp` | Node.js / TypeScript | Producción 2D profesional: rigging headless `.psd` para **Adobe Character Animator** (`+Head`, 14 visemas, Head Turner 3/5 ángulos, física `Dangle`/`Draggable`/`Fixed`, Puppet Doctor 0–100), Illustrator vectorial, TTS 48 kHz lip-sync, After Effects 2.5D y Blender Grease Pencil. | **38 tools MCP** | [`README.md`](packages/adobe-suite/README.md) |
| **3** | [`packages/motion-vfx/`](packages/motion-vfx/) | `after-effects-motion-engine` | Node.js / TypeScript | Plataforma **After Effects** v3.0: IR canónico con revisiones inmutables, puente vivo AE, óptica (Dolly Zoom, Fisheye, Snap Zooms), speed-ramps, emulación fílmica Kodak, tipografía brutalista TIME Style, Snorricam, fotónica/FLIR, mixed-media, vlog autónomo 22 fases y Data-Viz. | **72 tools MCP** | [`README.md`](packages/motion-vfx/README.md) |
| **4** | [`packages/stick-animator/`](packages/stick-animator/) | `stykanimate-mcp` | Node.js >=20 + Códec Python | Motor headless de animación 2D de figuras articuladas (*stick figures*) con Cinemática Inversa (IK), timeline por keyframes, lectura/escritura `.styk`/`.stkz`/`.stykmov`/`.piv`/`.stk`, transporte dual `stdio`/`http` y exportadores HTML5/MP4. | **26 tools MCP** | [`README.md`](packages/stick-animator/README.md) |
| **5** | [`packages/asset-orchestration-engine/`](packages/asset-orchestration-engine/) | `aoe-blender-mcp` | Python >=3.10 · MCP JSON-RPC 2.0 · Blender MCP · UE5 | **Asset Orchestration Engine (Fases F1–F80)** + **Universal Asset Factory (`UAF-81.0–81.92`)**: compilador determinista de intenciones 3D, niveles WFC 2D/3D, terrenos `.r16` con erosión hidráulica/térmica, IA GOAP NPC, puente live Blender/Hunyuan3D/Hyper3D Rodin/PolyHaven/Sketchfab + 4 tools headless offline. | **26 tools MCP** | [`README.md`](packages/asset-orchestration-engine/README.md) |
| **6** | [`packages/blender-procedural-lab/`](packages/blender-procedural-lab/) | `blender-procedural-lab` | Blender 5.2 LTS (`run_generator.py`) | Laboratorio masivo de síntesis 3D y PBR headless: personajes riggeados, solvers IK bimanuales, Material Test Bench Shader Balls Pro V5, Trim Sheets 2K, 90 activos modulares, 50 props maestros, bestiario 3D, 20 armas y exportadores FBX UE5. | **123 scripts `.py`** | [`README.md`](packages/blender-procedural-lab/README.md) |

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

    subgraph ENGINES["6 Motores Especializados (174 Tools MCP + 123 Generadores Blender)"]
        M1["1. ianimation-3d\n12 Tools MCP (Python)"]
        M2["2. adobe-animation-mcp\n38 Tools MCP (Node/TS)"]
        M3["3. after-effects-motion-engine\n72 Tools MCP (Node/TS)"]
        M4["4. stykanimate-mcp\n26 Tools MCP (Node/Py)"]
        M5["5. aoe-blender-mcp\n26 Tools MCP (Python/AOE+UAF)"]
        M6["6. blender-procedural-lab\n123 Scripts Blender 5.2"]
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

## 4. Explicación Completa de Todas las Herramientas (174 Tools MCP + 123 Scripts Blender)

> El detalle completo con parámetros tipados, obligatoriedad (`*`) y valores por defecto extraídos directamente del código fuente se mantiene sincronizado en **[`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md)** mediante `python scripts/generate_mcp_catalog.py`. Las mejoras aplicadas a cada herramienta se detallan en **[`docs/TOOL_IMPROVEMENTS_AUDIT.md`](docs/TOOL_IMPROVEMENTS_AUDIT.md)**.

<!-- BEGIN_ALL_TOOLS_REFERENCE -->

### 4.1 `ianimation-3d` — IANIMATION 3D AI Orchestrator (12 Tools MCP)

- **Comando MCP**: `python -m backend.main` · **Entrypoint**: [`backend/mcp/server.py`](backend/mcp/server.py)

| # | Herramienta | Categoría | Parámetros Clave | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `analyze_audio` | `3d-pipeline` | `audio_path*: string`, `separate_stems: boolean=true`, `tempo_hint: number=null` | Extract musical BPM, rhythm onsets, and beat timestamps from audio. |
| 2 | `image_to_3d` | `3d-pipeline` | `image_path*: string`, `provider: string="auto"`, `texture_resolution: integer=1024`, `output_path: string=null` | Generate a 3D textured mesh (.glb/.obj) with PBR maps via selected AI or volumetric provider. |
| 3 | `auto_rig` | `3d-pipeline` | `mesh_path*: string`, `skeleton_type: string="ue5_mannequin"`, `output_path: string=null`, `engine: string="auto"` | Bind an anatomical skeletal hierarchy (UE5, Mixamo, Avian, Canine) to a static 3D mesh. |
| 4 | `extract_mocap` | `3d-pipeline` | `video_path*: string`, `target_fps: integer=30`, `output_path: string=null` | Extract 3D skeletal motion capture animation from reference video. |
| 5 | `build_ue5_scene` | `3d-pipeline` | `scene_config*: object` | Assemble an Unreal Engine 5 Level Sequence with lighting and camera. |
| 6 | `build_scene` | `3d-pipeline` | `scene_config*: object`, `engine: string="ue5"` | Assemble a 3D scene targeting either Unreal Engine 5 or headless Blender 5.2 LTS. |
| 7 | `render_video` | `3d-pipeline` | `scene_path*: string`, `output_path*: string`, `fps: integer=60`, `resolution: string="1920x1080"`, `warmup_frames: integer=15`, `anti_aliasing_samples: integer=8`, `engine: string="auto"` | Render final MP4 video or still via UE5 MRQ or headless Blender (--factory-startup). |
| 8 | `list_monorepo_subsystems` | `monorepo-discovery` | `include_details: boolean=true` | List all 6 unified monorepo packages, paths, and disk integrity metrics. |
| 9 | `search_monorepo_tools` | `monorepo-discovery` | `query: string=""`, `domain: string=null` | Search MCP tools and generators across all 6 unified animation engines. |
| 10 | `describe_monorepo_tool` | `monorepo-discovery` | `tool_name*: string` | Return full schema, parameter list, runtime, and routing details for any monorepo tool. |
| 11 | `check_environment_health` | `monorepo-discovery` | *(sin parámetros)* | Probe local runtimes (Python, Node, Blender 5.2, FFmpeg) and live UE5/Blender MCP bridges. |
| 12 | `execute_blender_generator` | `monorepo-discovery` | `script_name*: string`, `output_dir: string=null`, `extra_args: array=null`, `dry_run: boolean=false`, `timeout_seconds: integer=300` | Safely validate or run any of the 123 procedural Blender scripts in packages/blender-procedural-lab/. |

### 4.2 `adobe-animation-mcp` — Adobe Animation Suite & Character Animator MCP (38 Tools MCP)

- **Comando MCP**: `npx tsx packages/adobe-suite/src/index.ts` · **Entrypoint**: [`packages/adobe-suite/src/index.ts`](packages/adobe-suite/src/index.ts)

<details>
<summary><strong>Ver las 38 herramientas de <code>adobe-animation-mcp</code></strong></summary>

| # | Herramienta | Categoría | Descripción |
| :---: | :--- | :--- | :--- |
| 1 | `ch_scaffold_puppet` | `character-animator` | Generate rigged PSD puppet with +Head, 14 visemes, and Dangle/Fixed physics. |
| 2 | `ch_scaffold_multi_angle_puppet` | `character-animator` | Generate 3-view or 5-view Multi-Angle Head Turner PSD puppet. |
| 3 | `ch_scaffold_walk_puppet` | `character-animator` | Generate multi-view Walk behavior rigged PSD puppet with limb tags. |
| 4 | `ch_slice_artwork_to_puppet` | `character-animator` | Convert 2D artwork parameters into an anatomically sliced puppet PSD. |
| 5 | `ch_add_puppet_triggers_and_physics` | `character-animator` | Inject emotional swap sets, tears cycle, hand triggers, and breathing. |
| 6 | `ch_audit_puppet_deep` | `character-animator` | Audit PSD/AI puppet scoring 0-100 on independence, visemes, limbs, and physics. |
| 7 | `ch_auto_repair_puppet` | `character-animator` | Auto-repair missing head/limb independence tags and puppet structure. |
| 8 | `ch_prepare_recording_take` | `character-animator` | Bundle 48kHz speech WAV, viseme JSON cues, trigger sheet, and AE JSX script. |
| 9 | `ch_validate_puppet` | `character-animator` | Inspect existing PSD compliance against Adobe Character Animator rigging rules. |
| 10 | `ch_launch_character_animator` | `character-animator` | Launch Adobe Character Animator opening a target puppet or project. |
| 11 | `ch_inspect_environment` | `character-animator` | Report installed paths for Character Animator, Illustrator, AE, and Blender. |
| 12 | `ch_get_roadmap_status` | `character-animator` | Return active phase progress of the Adobe Animation Roadmap. |
| 13 | `ae_execute_jsx` | `after-effects-25d` | Execute an ExtendScript (.jsx) script in Adobe After Effects via CLI bridge. |
| 14 | `ae_import_puppet_scene` | `after-effects-25d` | Import 2D puppet PSD/AI or Character Animator scene into After Effects. |
| 15 | `ae_render_comp` | `after-effects-25d` | Trigger headless background rendering via Adobe aerender. |
| 16 | `ae_generate_scene_manifest` | `after-effects-25d` | Create standard 2.5D Scene Manifest JSON + ExtendScript constructor. |
| 17 | `ae_setup_25d_stage` | `after-effects-25d` | Assemble full 2.5D parallax camera stage in After Effects. |
| 18 | `ae_apply_animation_expressions` | `after-effects-25d` | Apply squash/stretch, audio bounce, camera shake, or blink expressions. |
| 19 | `ae_batch_render_queue` | `after-effects-25d` | Batch enqueue compositions to aerender with H.264/ProRes 4444 output. |
| 20 | `ai_execute_jsx` | `illustrator-vector` | Execute ExtendScript (.jsx) inside Adobe Illustrator via automation bridge. |
| 21 | `ai_create_document` | `illustrator-vector` | Create vector document in Adobe Illustrator with custom artboard dimensions. |
| 22 | `ai_trace_and_clean_sketch` | `illustrator-vector` | Vectorize raster sketch using Illustrator Image Trace and expand paths. |
| 23 | `ai_auto_rig_slice` | `illustrator-vector` | Sort vector artwork paths spatially into Character Animator layer groups. |
| 24 | `ai_apply_color_palette` | `illustrator-vector` | Harmonize character palette using designer themes or custom hex swatches. |
| 25 | `ai_export_character_package` | `illustrator-vector` | Export active Illustrator character to .ai puppet and optimized .svg. |
| 26 | `audio_generate_speech` | `neural-audio-lipsync` | Synthesize clean 48kHz 16-bit PCM WAV dialogue for lip-sync. |
| 27 | `audio_calculate_viseme_cues` | `neural-audio-lipsync` | Compute phoneme/viseme timeline cues (Ah, Ee, Oh, M, etc.) from text. |
| 28 | `audio_generate_expressive_speech` | `neural-audio-lipsync` | Synthesize multi-lingual emotional neural speech resampled to 48kHz PCM. |
| 29 | `audio_export_lip_sync_markers` | `neural-audio-lipsync` | Export viseme timeline markers to AE .jsx, JSON Cue Sheet, or CSV. |
| 30 | `audio_list_available_voices` | `neural-audio-lipsync` | List available neural regional voices (MX, ES, US, JP, etc.). |
| 31 | `blender_execute_script` | `blender-25d` | Execute headless Python script in Blender (bpy) without GUI. |
| 32 | `blender_render_frame` | `blender-25d` | Render 3D scene, background, or Grease Pencil element to PNG. |
| 33 | `blender_scaffold_3d_room` | `blender-25d` | Generate procedural architectural room (anime bedroom, cyberpunk, studio). |
| 34 | `blender_render_parallax_passes` | `blender-25d` | Render Beauty RGBA, Shadow Catcher Alpha, and Z-Depth/Mist passes. |
| 35 | `blender_grease_pencil_sketch` | `blender-25d` | Generate stylized 2D Grease Pencil strokes in 3D space. |
| 36 | `render_preview_frame_to_base64` | `autonomous-pipelines` | Encode rendered image or animation frame as Base64 PNG/JPEG in MCP. |
| 37 | `pipeline_create_talking_character` | `autonomous-pipelines` | One-click puppet PSD + 48kHz neural speech WAV + lip-sync cues. |
| 38 | `pipeline_render_social_clip` | `autonomous-pipelines` | One-click 9:16/16:9 composite package of puppet, 2.5D stage, and audio. |

</details>

### 4.3 `after-effects-motion-engine` — After Effects Motion Graphics & VFX Engine (72 Tools MCP)

- **Comando MCP**: `npx tsx packages/motion-vfx/src/index.ts` · **Entrypoint**: [`packages/motion-vfx/src/index.ts`](packages/motion-vfx/src/index.ts)

<details>
<summary><strong>Ver las 72 herramientas de <code>after-effects-motion-engine</code></strong></summary>

| # | Herramienta | Categoría | Descripción |
| :---: | :--- | :--- | :--- |
| 1 | `create_video_from_script` | `project-runtime` | Orchestrate multi-agent audiovisual project in canonical IR from script. |
| 2 | `export_to_after_effects_jsx` | `project-runtime` | Compile canonical project or composition into Adobe AE ExtendScript (.jsx). |
| 3 | `get_timeline_preview_frame` | `project-runtime` | Inspect evaluated visual and temporal frame state at timestamp t. |
| 4 | `apply_viral_caption_style` | `project-runtime` | Apply kinetic typography/caption presets creating an immutable revision. |
| 5 | `create_project` | `project-runtime` | Create persistent versioned project envelope in production runtime. |
| 6 | `open_project` | `project-runtime` | Open existing persistent project with recovery and active editing session. |
| 7 | `save_project` | `project-runtime` | Save project envelope applying optimistic concurrency checks. |
| 8 | `close_project` | `project-runtime` | Close active project session releasing concurrency locks. |
| 9 | `get_project_status` | `project-runtime` | Query runtime status, revision HEAD, lock state, and health report. |
| 10 | `list_project_revisions` | `project-runtime` | List immutable revision history for a persistent project. |
| 11 | `diff_project_revisions` | `project-runtime` | Calculate structural and semantic diff between two revisions. |
| 12 | `restore_project_revision` | `project-runtime` | Restore historical revision non-destructively as a new revision. |
| 13 | `validate_project` | `project-runtime` | Execute 6-layer non-mutating validation on a project. |
| 14 | `cancel_operation` | `project-runtime` | Cooperatively cancel an active long-running runtime operation. |
| 15 | `run-script` | `ae-live-bridge` | Run a predefined ExtendScript bridge command inside Adobe After Effects. |
| 16 | `get-results` | `ae-live-bridge` | Retrieve JSON results from the last script executed in After Effects. |
| 17 | `create-composition` | `ae-live-bridge` | Create a new After Effects composition with width, height, fps, duration. |
| 18 | `apply-effect` | `ae-live-bridge` | Apply an After Effects native/plugin effect to a target layer. |
| 19 | `list-presets` | `ae-live-bridge` | List available After Effects .ffx presets installed on the host. |
| 20 | `set-audio-levels` | `ae-live-bridge` | Set audio gain levels in dB on an audio or AV layer. |
| 21 | `transcribe_local_audio` | `social-and-vlog` | Transcribe local video/audio phonetically word-by-word at zero API cost. |
| 22 | `detect_viral_clips` | `social-and-vlog` | Extract top viral 30s-60s segments scored 0-100 from transcripts and energy. |
| 23 | `package_social_release` | `social-and-vlog` | Generate A/B High-CTR titles, chapters, and viral hashtags. |
| 24 | `auto_reframe_video` | `social-and-vlog` | Calculate dynamic pan-and-scan keyframes from 16:9 to 9:16 vertical. |
| 25 | `vlog_generate_jump_cut_plan` | `social-and-vlog` | Compute silence removal, phonetic word boundary protection, and punch-ins. |
| 26 | `vlog_classify_footage` | `social-and-vlog` | Classify raw footage into A-Roll, B-Roll, Timelapse, Action, Photo, Screen. |
| 27 | `vlog_match_broll` | `social-and-vlog` | Rank and match B-Roll clips against narrative intent with multicriteria scoring. |
| 28 | `vlog_produce` | `social-and-vlog` | Orchestrate 22-phase multi-lingual vlog production into AE ExtendScript. |
| 29 | `vlog_get_status` | `social-and-vlog` | Retrieve runtime status and deliverable manifest of a vlog production run. |
| 30 | `editorial_compile_data_visualization` | `editorial-dataviz-qa` | Compile structured datasets into animated AE DataViz specs. |
| 31 | `editorial_dataviz_to_jsx` | `editorial-dataviz-qa` | Transpile DataViz IR AST into executable After Effects JSX. |
| 32 | `editorial_parse_dataset` | `editorial-dataviz-qa` | Parse raw CSV or JSON text into a normalized DataSet structure. |
| 33 | `editorial_run_qa` | `editorial-dataviz-qa` | Audit Editorial Document against v4 structural, pacing, visual, audio QA rules. |
| 34 | `editorial_compare_revisions` | `editorial-dataviz-qa` | Perform semantic diff analysis between two editorial revisions. |
| 35 | `editorial_generate_trim_plan` | `editorial-dataviz-qa` | Compute semantic trimming and best take selection across segments. |
| 36 | `editorial_detect_redundancy` | `editorial-dataviz-qa` | Flag semantically redundant arguments and repetitive dialogue. |
| 37 | `compose_text_behind_subject` | `compositing-and-vision` | Assemble 3-layer depth sandwich placing editorial text behind subject. |
| 38 | `compose_multi_take_clones` | `compositing-and-vision` | Weave multiple takes of a subject into a seamless single-plate clone shot. |
| 39 | `detect_subjects_in_clip` | `compositing-and-vision` | Detect subject bounding boxes and silhouette contour points in frames. |
| 40 | `apply_snap_zooms_to_timeline` | `optics-temporal-film` | Apply percussive snap/crash zooms with inertial bounce on beats. |
| 41 | `apply_fisheye_optics` | `optics-temporal-film` | Apply 90s vintage fisheye barrel distortion and chromatic aberration. |
| 42 | `compile_dolly_zoom` | `optics-temporal-film` | Compute exact scale compensation curves for virtual Vertigo Dolly Zoom. |
| 43 | `apply_posterize_time` | `optics-temporal-film` | Apply variable stylized frame rates (12fps anime, 8fps stop-motion). |
| 44 | `compile_speed_ramp_to_beat` | `optics-temporal-film` | Build C^1 time remapping speed ramps landing slow-motion on beat drop. |
| 45 | `compile_temporal_orchestration` | `optics-temporal-film` | Orchestrate Posterize Time, Speed Ramps, and Stutter Freeze into AE plan. |
| 46 | `apply_film_grain_and_halation` | `optics-temporal-film` | Apply 16mm/35mm organic grain and Kodak Vision3 red halation glow. |
| 47 | `apply_auteur_color_grading` | `optics-temporal-film` | Apply auteur color grading LUTs (Tyler Pastel, Kendrick BW, MiniDV Acid). |
| 48 | `compile_film_emulation_plan` | `optics-temporal-film` | Consolidate grain, halation, gate weave, and grading into AE plan. |
| 49 | `apply_machine_gun_flash_cuts` | `rhythm-and-typography` | Generate frame-quantized stroboscopic flash cuts and burst interleaving. |
| 50 | `apply_blackout_vacuum_drop` | `rhythm-and-typography` | Insert absolute blackout vacuum window before musical beat drop. |
| 51 | `compile_syncopated_rhythm_cut` | `rhythm-and-typography` | Assemble syncopated flash bursts and pre-drop blackouts in AE. |
| 52 | `apply_brutalist_kinetic_title` | `rhythm-and-typography` | Create ultra-bold brutalist editorial title with vertical stretch & negative tracking. |
| 53 | `apply_liquid_chrome_text_effect` | `rhythm-and-typography` | Apply reflective liquid chrome shader with bevel and turbulent displacement. |
| 54 | `compile_perspective_anchored_typography` | `rhythm-and-typography` | Consolidate brutalist text, liquid chrome, 3D orientation, and word slam. |
| 55 | `apply_snorricam_body_lock` | `spatial-mechanics-photonics` | Lock subject to frame center transferring inertia to mirrored background. |
| 56 | `apply_infinite_zoom_portal` | `spatial-mechanics-photonics` | Generate super-exponential crash zoom wormhole portal transitions. |
| 57 | `compile_spatial_cinematography_plan` | `spatial-mechanics-photonics` | Consolidate Snorricam, infinite zoom portals, and parallax wipes. |
| 58 | `apply_centrifugal_gyro_roll` | `spatial-mechanics-photonics` | Execute 360-degree Z-axis centrifugal barrel rolls with scale guard. |
| 59 | `apply_directional_whip_pan` | `spatial-mechanics-photonics` | Generate invisible directional whip-pan match cut with symmetric blur. |
| 60 | `compile_dynamic_mechanics_plan` | `spatial-mechanics-photonics` | Consolidate gyro rolls, whip-pan match cuts, and lens breathing. |
| 61 | `apply_shutter_drag_echo` | `spatial-mechanics-photonics` | Emulate slow-shutter kinetic ghosting trails via ADBE Echo decay. |
| 62 | `apply_anamorphic_streak_flare` | `spatial-mechanics-photonics` | Generate horizontal anamorphic optical streak flares over highlights. |
| 63 | `apply_flir_thermal_vision` | `spatial-mechanics-photonics` | Apply FLIR infrared thermal false-color shader with edge contours. |
| 64 | `compile_photonics_plan` | `spatial-mechanics-photonics` | Consolidate shutter drag, anamorphic flares, prism star, and FLIR thermal. |
| 65 | `apply_manga_impact_frame` | `mixed-media-and-kinetics` | Insert 1-2 frame stroboscopic manga high-contrast impact cuts. |
| 66 | `apply_procedural_speed_lines` | `mixed-media-and-kinetics` | Generate convergent anime speed lines with central exclusion zone. |
| 67 | `apply_film_sprocket_holes` | `mixed-media-and-kinetics` | Simulate 35mm/16mm film sprocket holes with KeyKode marginal text. |
| 68 | `compile_mixed_media_plan` | `mixed-media-and-kinetics` | Consolidate impact frames, speed lines, sprockets, paper tear, and boil. |
| 69 | `apply_audio_reactive_physics` | `mixed-media-and-kinetics` | Compute damped viscoelastic bounce and chromatic shift reacting to 808 sub-bass. |
| 70 | `apply_dynamic_aspect_ratio_breathing` | `mixed-media-and-kinetics` | Animate dynamic aspect ratio transitions (9:16, 1:1, 16:9, 2.39:1). |
| 71 | `apply_datamosh_pframe_glitch` | `mixed-media-and-kinetics` | Emulate Y2K MPEG I-frame loss and macroblock displacement glitches. |
| 72 | `compile_stem_kinetics_plan` | `mixed-media-and-kinetics` | Consolidate 808 bounce physics, breathing mattes, and datamosh into AE plan. |

</details>

### 4.4 `stykanimate-mcp` — StykAnimate 2D Stick-Figure IK Engine (26 Tools MCP)

- **Comando MCP**: `node packages/stick-animator/stykanimate-mcp/src/index.js` · **Entrypoint**: [`packages/stick-animator/stykanimate-mcp/src/index.js`](packages/stick-animator/stykanimate-mcp/src/index.js)

<details>
<summary><strong>Ver las 26 herramientas de <code>stykanimate-mcp</code></strong></summary>

| # | Herramienta | Categoría | Descripción |
| :---: | :--- | :--- | :--- |
| 1 | `capabilities` | `capabilities` | Report supported formats (.styk, .stkz, .stykmov, .piv, .stk), Python codec, and open projects. |
| 2 | `project_open` | `project-lifecycle` | Open a StykAnimate (.styk/.stkz) or Pivot (.piv/.stk) file as active project. |
| 3 | `project_close` | `project-lifecycle` | Close open project and release editor session. |
| 4 | `project_describe` | `project-lifecycle` | Report canvas size, frame rate, keyframes, and figure definitions. |
| 5 | `project_validate` | `project-lifecycle` | Validate open project consistency and integrity. |
| 6 | `project_save` | `project-lifecycle` | Write open project cleanly to disk. |
| 7 | `project_timeline` | `project-lifecycle` | List full timeline structure, ticks, and keyframe sequence. |
| 8 | `project_seek` | `project-lifecycle` | Seek editor playhead to a specified keyframe index. |
| 9 | `figure_list` | `figures` | List active figure instances with IDs, names, layers, position, and scale. |
| 10 | `figure_describe` | `figures` | Report full joint hierarchy, parent links, lengths, and bend handles of a figure. |
| 11 | `figure_add` | `figures` | Instantiate a figure definition on the active keyframe. |
| 12 | `figure_duplicate` | `figures` | Duplicate a figure including its current pose into a target keyframe. |
| 13 | `figure_delete` | `figures` | Remove a figure instance cleanly from a keyframe. |
| 14 | `figure_transform` | `figures` | Translate, rotate, scale, flip, or align a figure instance on canvas. |
| 15 | `pose_evaluate` | `pose-and-ik` | Solve forward/inverse kinematics and return joint positions in canvas pixels. |
| 16 | `pose_set` | `pose-and-ik` | Set joint angles, segment lengths, and bends on a figure pose. |
| 17 | `pose_ik_set` | `pose-and-ik` | Move inverse kinematics target of a joint (e.g., hand or foot placement). |
| 18 | `pose_set_ik` | `pose-and-ik` | Enable/disable or pin/unpin inverse kinematics controller targets on a joint. |
| 19 | `pose_reset` | `pose-and-ik` | Reset figure pose back to its definition rest pose. |
| 20 | `layer_list` | `layers-and-styles` | List project layers with z-order, visibility, and lock state. |
| 21 | `layer_edit` | `layers-and-styles` | Create, rename, delete, reorder layers, or move figures between layers. |
| 22 | `style_set` | `layers-and-styles` | Update figure color, opacity, or stroke thickness styling. |
| 23 | `keyframe_edit` | `timeline-and-history` | Add, delete, duplicate, or reorder animation keyframes. |
| 24 | `keyframe_timing` | `timeline-and-history` | Modify keyframe tick duration or global project FPS. |
| 25 | `history_undo` | `timeline-and-history` | Undo the most recent non-destructive project edit. |
| 26 | `history_redo` | `timeline-and-history` | Redo the previously undone project edit. |

</details>

### 4.5 `aoe-blender-mcp` — Asset Orchestration Engine (AOE) & Universal Asset Factory (26 Tools MCP)

- **Comando MCP**: `python packages/asset-orchestration-engine/mcp/server.py` · **Entrypoint**: [`packages/asset-orchestration-engine/mcp/server.py`](packages/asset-orchestration-engine/mcp/server.py)

<details>
<summary><strong>Ver las 26 herramientas de <code>aoe-blender-mcp</code></strong></summary>

| # | Herramienta | Categoría | Descripción |
| :---: | :--- | :--- | :--- |
| 1 | `execute_blender_code` | `blender-live-control` | Execute arbitrary Python (bpy) code inside the live Blender MCP socket server. |
| 2 | `get_scene_info` | `blender-live-control` | Get detailed information about the current Blender scene, objects, and materials. |
| 3 | `get_object_info` | `blender-live-control` | Retrieve transform, mesh topology, bounding box, and material slots for a Blender object. |
| 4 | `get_viewport_screenshot` | `blender-live-control` | Capture and save a 3D viewport screenshot from the active Blender session. |
| 5 | `set_texture` | `blender-live-control` | Apply downloaded or generated PBR texture maps onto a target Blender object material. |
| 6 | `generate_hunyuan3d_model` | `hunyuan3d-generation` | Generate a 3D textured mesh asset via Tencent Hunyuan3D from text or reference image. |
| 7 | `get_hunyuan3d_status` | `hunyuan3d-generation` | Check whether Hunyuan3D integration is enabled and configured in Blender MCP. |
| 8 | `poll_hunyuan_job_status` | `hunyuan3d-generation` | Poll asynchronous Hunyuan3D generation job status until completion. |
| 9 | `import_generated_asset_hunyuan` | `hunyuan3d-generation` | Import completed Hunyuan3D 3D model directly into the active Blender scene. |
| 10 | `generate_hyper3d_model_via_text` | `hyper3d-rodin-generation` | Generate a 3D asset via Hyper3D Rodin from a natural language text prompt. |
| 11 | `generate_hyper3d_model_via_images` | `hyper3d-rodin-generation` | Generate a 3D asset via Hyper3D Rodin from single or multi-view reference images. |
| 12 | `get_hyper3d_status` | `hyper3d-rodin-generation` | Check Hyper3D Rodin API availability and quota status in Blender MCP. |
| 13 | `poll_rodin_job_status` | `hyper3d-rodin-generation` | Poll Hyper3D Rodin asynchronous generation task status. |
| 14 | `import_generated_asset` | `hyper3d-rodin-generation` | Import completed Hyper3D Rodin 3D mesh into the active Blender scene. |
| 15 | `get_polyhaven_status` | `polyhaven-assets` | Verify PolyHaven API integration status in Blender MCP. |
| 16 | `get_polyhaven_categories` | `polyhaven-assets` | List available PolyHaven asset categories for HDRIs, textures, or models. |
| 17 | `search_polyhaven_assets` | `polyhaven-assets` | Search PolyHaven catalog for CC0 HDRIs, PBR texture sets, and 3D models. |
| 18 | `download_polyhaven_asset` | `polyhaven-assets` | Download and import a PolyHaven HDRI, PBR texture set, or 3D model into Blender. |
| 19 | `get_sketchfab_status` | `sketchfab-repository` | Check Sketchfab API authentication and integration status in Blender MCP. |
| 20 | `search_sketchfab_models` | `sketchfab-repository` | Search downloadable 3D models in Sketchfab by keyword, category, and face count. |
| 21 | `get_sketchfab_model_preview` | `sketchfab-repository` | Fetch thumbnail preview of a Sketchfab model before downloading. |
| 22 | `download_sketchfab_model` | `sketchfab-repository` | Download and import a glTF/Blender model from Sketchfab into the active scene. |
| 23 | `aoe_generate_macro_landscape` | `uaf-headless-worldgen` | Generate deterministic terrain with hydraulic/thermal erosion, climate weightmaps (.r8), and UE5 .r16 heightmap. |
| 24 | `aoe_generate_wfc_level` | `uaf-headless-worldgen` | Solve a deterministic 2D Wave Function Collapse Sci-Fi interior level and export a UE5 level manifest JSON. |
| 25 | `aoe_inspect_world_modules` | `uaf-headless-worldgen` | Inspect available Core AOE (F1-F80) and Universal Asset Factory (UAF-81.*) Python modules. |
| 26 | `aoe_check_blender_bridge` | `uaf-headless-worldgen` | Probe TCP socket connectivity to the live Blender MCP addon (default localhost:9876). |

</details>

### 4.6 `blender-procedural-lab` — Generadores y Exportadores Headless Blender 5.2 (123 Scripts `.py`)

- **Ejecución segura CLI**: `python packages/blender-procedural-lab/run_generator.py --script <nombre.py> [--dry-run]`
- **Ejecución vía MCP**: `execute_blender_generator(script_name="...", dry_run=False)` en `ianimation-3d`

| Categoría | Cantidad | Ejemplos Clave |
| :--- | :---: | :--- |
| `generators/characters_and_rigs/` | **16** | `generar_personaje_riggeado_oficial.py`, `generar_testdummy_fiel_referencia.py`, `generar_supervivientes_y_mascota_oficial.py` |
| `generators/animations_and_ik/` | **15** | `generar_animaciones_locomocion_oficial.py`, `solver_exacto_bimanual.py`, `diagnosticar_bones_blender.py` |
| `generators/pbr_textures_and_benches/` | **19** | `generar_material_test_bench_v5.py`, `modular_procesar_mapas_pbr_cinematograficos.py`, `generar_trimsheet_industrial.py` |
| `generators/modular_kits_and_props/` | **64** | `generar_catalogo_modular_90_master_oficial.py`, `generar_bestiario_10_entidades_oficial.py`, `generar_lote1_props_maestros.py` |
| `exporters/` | **9** | `exportar_90_activos_modulares_fbx.py`, `exportar_bestiario_fbx.py`, `exportar_20_armas_fbx.py` |

Lista completa de los 123 scripts con enlaces directos en [`docs/MCP_CATALOG.md`](docs/MCP_CATALOG.md#6-blender-procedural-lab--laboratorio-procedural-blender-52-lts-123-scripts-py).

<!-- END_ALL_TOOLS_REFERENCE -->

---

## 5. Ejemplos de Invocación MCP (JSON-RPC 2.0 sobre `stdio`)

Todos los servidores Python (`ianimation-3d` y `aoe-blender-mcp`) y Node.js (`adobe-animation-mcp`, `after-effects-motion-engine`, `stykanimate-mcp`) responden a llamadas estándar MCP JSON-RPC 2.0:

### 5.1 Inicialización y Descubrimiento de Esquemas (`initialize` + `tools/list`)
```json
{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2024-11-05", "capabilities": {}, "clientInfo": {"name": "ai-agent", "version": "1.0"}}}
{"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}
```

### 5.2 Diagnóstico de Salud del Monorepo (`ianimation-3d` $\to$ `check_environment_health`)
```json
{
  "jsonrpc": "2.0",
  "id": 3,
  "method": "tools/call",
  "params": {
    "name": "check_environment_health",
    "arguments": {}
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
    "name": "aoe_generate_macro_landscape",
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
| **`9876`** | TCP JSON | AOE Blender MCP Addon | Puente interactivo de 22 tools (`execute_blender_code`, Hunyuan3D, Rodin, PolyHaven, Sketchfab). |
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
│   └── mcp/                            # FastMCPServer (JSON Schema), 12 tools y UnifiedAnimationRegistry
├── packages/
│   ├── 3d-ai-engine/                   # Descriptor del núcleo 3D raíz
│   ├── adobe-suite/                    # Motor #2 (adobe-animation-mcp — 38 tools MCP)
│   ├── motion-vfx/                     # Motor #3 (after-effects-motion-engine — 72 tools MCP)
│   ├── stick-animator/                 # Motor #4 (stykanimate-mcp — 26 tools MCP + códec Python)
│   ├── asset-orchestration-engine/     # Motor #5 (aoe-blender-mcp — 26 tools MCP + AOE F1–F80 + UAF)
│   ├── blender-procedural-lab/         # Motor #6 (123 generadores/exportadores Blender 5.2 + run_generator.py)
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

# 2. Arrancar servidores MCP JSON-RPC 2.0 en modo stdio
C:\Python314\python.exe -m backend.main --mode stdio                              # ianimation-3d (12 tools)
C:\Python314\python.exe packages\asset-orchestration-engine\mcp\server.py        # aoe-blender-mcp (26 tools)
node packages\stick-animator\stykanimate-mcp\src\index.js                        # stykanimate-mcp (26 tools)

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
