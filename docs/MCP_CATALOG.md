# Catálogo Maestro de Herramientas MCP Consolidadas y Generadores Procedurales (`MCP_CATALOG.md`)

> **Índice Auto-Verificado desde Código Fuente (Consolidación v2, cero `--legacy-tools`)**: **40 herramientas MCP consolidadas** distribuidas en **5 servidores MCP stdio JSON-RPC 2.0** (reducidas desde 174 tools fragmentadas — **−77%** sin perder capacidades) + **83 scripts canónicos activos en Blender 5.2 LTS** (`40` borradores obsoletos archivados en `archive/`).
> Configuración unificada lista para clientes MCP: [`mcp_servers.config.json`](../mcp_servers.config.json) · Generado determinísticamente por [`scripts/generate_mcp_catalog.py`](../scripts/generate_mcp_catalog.py).
> Convención de parámetros: `*` indica parámetro obligatorio.

---

## Resumen Ejecutivo de los 6 Subsistemas

| # | Servidor / Subsistema | ID | Runtime | Superficie Activa | Entrypoint MCP / CLI | README |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | **IANIMATION 3D AI Orchestrator** | `ianimation-3d` | `python` | **8 tools MCP** | `backend/mcp/server.py` | [`README.md`](../packages/3d-ai-engine/README.md) |
| 2 | **Adobe Animation Suite & Character Animator MCP** | `adobe-animation-mcp` | `node` | **8 tools MCP** | `packages/adobe-suite/src/index.ts` | [`README.md`](../packages/adobe-suite/README.md) |
| 3 | **After Effects Motion Graphics & VFX Engine** | `after-effects-motion-engine` | `node` | **12 tools MCP** | `packages/motion-vfx/src/index.ts` | [`README.md`](../packages/motion-vfx/README.md) |
| 4 | **StykAnimate 2D Stick-Figure IK Engine** | `stykanimate-mcp` | `node` | **6 tools MCP** | `packages/stick-animator/stykanimate-mcp/src/index.js` | [`README.md`](../packages/stick-animator/README.md) |
| 5 | **Blender 5.2 Procedural 3D & PBR Texture Lab** | `blender-procedural-lab` | `blender-python` | **83 scripts `.py`** | `packages/blender-procedural-lab/run_generator.py` | [`README.md`](../packages/blender-procedural-lab/README.md) |
| 6 | **Asset Orchestration Engine (AOE) & Universal Asset Factory** | `aoe-blender-mcp` | `python` | **6 tools MCP** | `packages/asset-orchestration-engine/mcp/server.py` | [`README.md`](../packages/asset-orchestration-engine/README.md) |

---

## 1. `ianimation-3d` — IANIMATION 3D AI Orchestrator (8 Tools MCP)

- **Comando MCP (`stdio`)**: `python -m backend.main`
- **Entrypoint**: [`backend/mcp/server.py`](../backend/mcp/server.py)
- **Documentación del Paquete**: [`packages/3d-ai-engine/README.md`](../packages/3d-ai-engine/README.md)

| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `analyze_audio` | `3d-pipeline` | `audio_path*: string`, `separate_stems: boolean=true`, `tempo_hint: number=null` | Extract musical BPM, rhythm onsets, stems, and beat timestamps from audio. |
| 2 | `image_to_3d` | `3d-pipeline` | `image_path*: string`, `provider: string="auto"`, `texture_resolution: integer=1024`, `output_path: string=null` | Generate a 3D textured mesh (.glb/.obj) with PBR maps via selected AI or volumetric provider. |
| 3 | `auto_rig` | `3d-pipeline` | `mesh_path*: string`, `skeleton_type: string="ue5_mannequin"`, `output_path: string=null`, `engine: string="auto"` | Bind an anatomical skeletal hierarchy (UE5 53-bone, Mixamo 21-bone, Avian, Canine) to a static 3D mesh. |
| 4 | `extract_mocap` | `3d-pipeline` | `video_path*: string`, `target_fps: integer=30`, `output_path: string=null` | Extract 3D skeletal motion capture animation from reference video. |
| 5 | `build_scene` | `3d-pipeline` | `scene_config*: object`, `engine: string(ue5|blender)` | Assemble a 3D scene with lighting and camera targeting Unreal Engine 5 ('ue5') or headless Blender 5.2 ('blender'). |
| 6 | `render_video` | `3d-pipeline` | `scene_path*: string`, `output_path*: string`, `fps: integer=60`, `resolution: string="1920x1080"`, `warmup_frames: integer=15`, `anti_aliasing_samples: integer=8`, `engine: string(auto|ue5|blender)` | Render final MP4 video or still via UE5 MRQ or headless Blender (--factory-startup). |
| 7 | `execute_blender_generator` | `monorepo-gateway` | `action: string(run|dry_run|list)`, `script_name: string=null`, `category: string=null`, `output_dir: string=null`, `extra_args: array=null`, `timeout_seconds: integer=300` | List, dry-run validate, or run canonical procedural Blender scripts in packages/blender-procedural-lab/. |
| 8 | `monorepo_inspect` | `monorepo-gateway` | `action: string(health|subsystems|search|describe)`, `query: string=""`, `domain: string=null`, `tool_name: string=null`, `include_details: boolean=true` | Inspect monorepo health, 6-subsystem integrity, cross-engine tool search, or full tool schema details. |

---

## 2. `adobe-animation-mcp` — Adobe Animation Suite & Character Animator MCP (8 Tools MCP)

- **Comando MCP (`stdio`)**: `npx tsx packages/adobe-suite/src/index.ts`
- **Entrypoint**: [`packages/adobe-suite/src/index.ts`](../packages/adobe-suite/src/index.ts)
- **Documentación del Paquete**: [`packages/adobe-suite/README.md`](../packages/adobe-suite/README.md)

| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `adobe_puppet_build` | `character-animator` | `mode*: enum(standard|multi_angle|walk|from_artwork|add_triggers_physics)`, `character_name: string`, `output_path: string`, `psd_path: string`, `image_path: string`, `views: string`, `…` | Build or enrich Character Animator .psd puppets (standard 14 visemes, multi-angle Head Turner, Walk rig, artwork slice, triggers/physics). |
| 2 | `adobe_puppet_doctor` | `character-animator` | `action*: enum(audit|validate|repair)`, `file_path: string`, `input_psd_path: string`, `output_psd_path: string` | Audit (0-100 rigging score), validate compliance, or auto-repair independence/physics tags on .psd/.ai puppets. |
| 3 | `adobe_puppet_session` | `character-animator` | `action*: enum(prepare_take|launch)`, `character_name: string`, `puppet_psd_path: string`, `output_dir: string`, `speech_text: string`, `audio_path: string`, `…` | Bundle complete Character Animator recording takes (48kHz WAV, viseme JSON, trigger sheet, AE JSX) or launch Character Animator. |
| 4 | `adobe_illustrator` | `illustrator-vector` | `action*: enum(create_document|trace_sketch|auto_rig_slice|apply_palette|export_package|execute_jsx)`, `document_name: string`, `width: number`, `height: number`, `image_path: string`, `preset: string`, `…` | Automate Adobe Illustrator vector workflows: create artboards, vectorize sketches, auto-rig slice, harmonize palettes, export .ai/.svg, or run JSX. |
| 5 | `adobe_voice_lipsync` | `neural-audio-lipsync` | `action*: enum(synthesize_speech|calculate_visemes|export_markers|list_voices)`, `text: string`, `output_path: string`, `voice: string`, `voice_name: string`, `emotion_preset: string`, `…` | Synthesize 48kHz standard/expressive neural speech WAV, calculate phoneme/viseme cues, export lip-sync markers (.jsx/.json/.csv), or list voices. |
| 6 | `adobe_25d_stage` | `after-effects-25d` | `action*: enum(generate_manifest|setup_stage|apply_expression|import_puppet|render_comp|batch_render|execute_jsx)`, `scene_name: string`, `manifest_path: string`, `output_manifest_path: string`, `output_script_path: string`, `file_path: string`, `…` | Stage 2D puppets in After Effects 2.5D parallax compositions: manifests, 3D camera rigs, bounce expressions, puppet import, and aerender jobs. |
| 7 | `adobe_pipeline_produce` | `autonomous-pipelines` | `pipeline*: enum(talking_character|social_clip)`, `character_name: string`, `dialogue_text: string`, `project_name: string`, `output_dir: string`, `character_file: string`, `…` | One-click 2D production pipelines: complete talking character (PSD + 48kHz WAV + lip-sync) or 9:16/16:9 social clip package. |
| 8 | `adobe_diagnostics` | `autonomous-pipelines` | `action*: enum(environment|roadmap|preview_base64)`, `file_path: string`, `blend_file: string`, `frame_number: number` | Inspect installed Adobe suite environment, query roadmap status, or encode preview frames as Base64 PNG/JPEG. |

---

## 3. `after-effects-motion-engine` — After Effects Motion Graphics & VFX Engine (12 Tools MCP)

- **Comando MCP (`stdio`)**: `npx tsx packages/motion-vfx/src/index.ts`
- **Entrypoint**: [`packages/motion-vfx/src/index.ts`](../packages/motion-vfx/src/index.ts)
- **Documentación del Paquete**: [`packages/motion-vfx/README.md`](../packages/motion-vfx/README.md)

| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |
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

---

## 4. `stykanimate-mcp` — StykAnimate 2D Stick-Figure IK Engine (6 Tools MCP)

- **Comando MCP (`stdio`)**: `node packages/stick-animator/stykanimate-mcp/src/index.js`
- **Entrypoint**: [`packages/stick-animator/stykanimate-mcp/src/index.js`](../packages/stick-animator/stykanimate-mcp/src/index.js)
- **Documentación del Paquete**: [`packages/stick-animator/README.md`](../packages/stick-animator/README.md)

| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `styk_capabilities` | `capabilities` | *(sin parámetros)* | Report supported formats (.styk, .stkz, .stykmov, .piv, .stk), Python Pivot codec status, and currently open projects. |
| 2 | `styk_project` | `project-and-figures` | `action*: enum(open|close|describe|validate|save|timeline|seek)`, `params: object` | Manage stick-figure project lifecycle: open, close, describe, validate, save, list timeline ticks, or seek playhead. |
| 3 | `styk_figure` | `project-and-figures` | `action*: enum(list|describe|add|duplicate|delete|transform)`, `params: object` | List, describe joint hierarchies, instantiate, duplicate, delete, or transform stick-figure instances across keyframes. |
| 4 | `styk_pose` | `pose-layers-timeline` | `action*: enum(evaluate|set|ik_move|ik_config|reset)`, `params: object` | Evaluate solved FK/IK joint coordinates, set joint angles/root poses, move IK end-effectors, configure IK pins/chains, or reset pose. |
| 5 | `styk_layer_style` | `pose-layers-timeline` | `action*: enum(layer_list|layer_edit|style_set)`, `params: object` | List/create/rename/reorder/delete z-ordered layers and update figure/segment colors, opacity, and stroke thickness. |
| 6 | `styk_timeline` | `pose-layers-timeline` | `action*: enum(keyframe_edit|keyframe_timing|undo|redo)`, `params: object` | Edit keyframes (add/delete/duplicate/reorder), adjust tick timing/FPS/canvas dimensions, and undo/redo edits. |

---

## 5. `aoe-blender-mcp` — Asset Orchestration Engine (AOE) & Universal Asset Factory (6 Tools MCP)

- **Comando MCP (`stdio`)**: `python packages/asset-orchestration-engine/mcp/server.py`
- **Entrypoint**: [`packages/asset-orchestration-engine/mcp/server.py`](../packages/asset-orchestration-engine/mcp/server.py)
- **Documentación del Paquete**: [`packages/asset-orchestration-engine/README.md`](../packages/asset-orchestration-engine/README.md)

| # | Herramienta MCP | Categoría | Parámetros y Acciones (`enum`) | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `blender_live` | `blender-live-and-ai` | `action*: string(bridge_health|scene_info|object_info|execute_code|viewport_screenshot|set_texture)`, `code: string`, `object_name: string`, `texture_id: string`, `max_size: integer=1000`, `host: string="localhost"`, `port: integer=9876`, `timeout_seconds: number=15.0`, `user_prompt: string=""` | Control live Blender TCP bridge (:9876): bridge_health, scene_info, object_info, execute_code, viewport_screenshot, or set_texture. |
| 2 | `blender_ai_3d_gen` | `blender-live-and-ai` | `provider*: string(hunyuan3d|rodin)`, `action*: string(status|generate|poll|import|generate_and_import)`, `text_prompt: string`, `input_image_url: string`, `input_image_urls: array`, `input_image_paths: array`, `bbox_condition: array`, `job_id: string`, `request_id: string`, `subscription_key: string`, `task_uuid: string`, `name: string="Generated_3D_Asset"`, `zip_file_url: string`, `poll_interval_seconds: number=3.0`, `max_wait_seconds: number=180.0`, `user_prompt: string=""` | Generate, poll, and import AI 3D meshes via Tencent Hunyuan3D or Hyper3D Rodin (includes atomic generate_and_import with auto-polling). |
| 3 | `blender_asset_library` | `blender-live-and-ai` | `source*: string(polyhaven|sketchfab)`, `action*: string(status|categories|search|preview|download)`, `asset_type: string(all|hdris|textures|models)`, `categories: string`, `query: string`, `count: integer=20`, `downloadable: boolean=true`, `asset_id: string`, `uid: string`, `resolution: string="1k"`, `file_format: string`, `target_size: number=1.0`, `user_prompt: string=""` | Search, preview, and download-import CC0 HDRIs, PBR textures, and 3D models into Blender from PolyHaven or Sketchfab. |
| 4 | `aoe_generate_terrain` | `uaf-headless-worldgen` | `name: string="AOE_Terrain"`, `width: integer=128`, `height: integer=128`, `seed: integer=42`, `hydraulic_droplets: integer=2500`, `thermal_iterations: integer=6`, `output_dir: string="outputs/aoe_landscapes"` | Generate deterministic offline UAF macro-landscape heightfield with hydraulic/thermal erosion, .r8 climate weightmaps, and UE5 .r16 heightmap. |
| 5 | `aoe_generate_wfc_level` | `uaf-headless-worldgen` | `width: integer=7`, `height: integer=7`, `seed: integer=42`, `tile_size_meters: number=4.0`, `output_path: string="outputs/aoe_levels/wfc_level.json"` | Solve a deterministic offline 2D Wave Function Collapse Sci-Fi interior level grid and export a UE5 level manifest JSON. |
| 6 | `aoe_inspect_modules` | `uaf-headless-worldgen` | `category: string(all|core|uaf)` | Inspect available Core AOE (Phases F1-F80) and Universal Asset Factory (UAF-81.0..81.92) Python modules. |

---

## 6. `blender-procedural-lab` — Laboratorio Procedural Blender 5.2 LTS (83 Scripts Canónicos `.py`)

- **Runner estandarizado CLI**: `python packages/blender-procedural-lab/run_generator.py --list` / `--script <nombre.py> [--dry-run]`
- **Invocación vía MCP**: `execute_blender_generator(action="list"|"dry_run"|"run", script_name="...")` en `ianimation-3d`
- **Iteraciones obsoletas archivadas**: `40` scripts antiguos (`v1..v10`, prototipos `test_*.py`) movidos a [`packages/blender-procedural-lab/archive/`](../packages/blender-procedural-lab/archive/README.md).

### `generators/characters_and_rigs/` — Personajes Riggeados y Estilización 3D (7 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`astra_blender_styling.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/astra_blender_styling.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`buscar_rotacion_upright.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/buscar_rotacion_upright.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`generar_lote3_personajes.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_lote3_personajes.py) | Generador automatizado para Astra Hazard: Rescue Squad |
| 4 | [`generar_personaje_fiel_referencia_v11.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v11.py) | Generador Procedural 1:1 Definitivo: BRAZOS CONECTADOS DE FORMA CONTINUA |
| 5 | [`generar_personaje_riggeado_oficial.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_riggeado_oficial.py) | Pipeline Oficial de Rigging y Malla Esquelética para Unreal Engine 5 |
| 6 | [`generar_supervivientes_y_mascota_oficial.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_supervivientes_y_mascota_oficial.py) | Pipeline Oficial de Modelado, Rigging y Exportación para Astra Hazard: |
| 7 | [`generar_testdummy_fiel_referencia.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_testdummy_fiel_referencia.py) | Generador oficial 1:1 de máxima fidelidad: Muñeco de Pruebas (SK_TestDummy_Ragdoll). |

### `generators/animations_and_ik/` — Animaciones, Locomoción y Solvers IK Bimanuales (7 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`diagnosticar_bones_blender.py`](../packages/blender-procedural-lab/generators/animations_and_ik/diagnosticar_bones_blender.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`generar_animaciones_combate_y_transporte_oficial.py`](../packages/blender-procedural-lab/generators/animations_and_ik/generar_animaciones_combate_y_transporte_oficial.py) | Generador OFICIAL y DEFINITIVO de Animaciones de Combate (Hacha Térmica), |
| 3 | [`generar_animaciones_locomocion_oficial.py`](../packages/blender-procedural-lab/generators/animations_and_ik/generar_animaciones_locomocion_oficial.py) | Generador Oficial Maestro de Animaciones de Locomoción y Posturas Tácticas para Astra Hazard. |
| 4 | [`solver_exacto_v2.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_exacto_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 5 | [`solver_pose_agarre_arma_v3.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_agarre_arma_v3.py) | Generador procedural headless Blender 5.2 LTS. |
| 6 | [`solver_pose_ik_blender.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_ik_blender.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`verificar_pose_con_socket_v2.py`](../packages/blender-procedural-lab/generators/animations_and_ik/verificar_pose_con_socket_v2.py) | Generador procedural headless Blender 5.2 LTS. |

### `generators/pbr_textures_and_benches/` — Shader Balls, Trim Sheets y Mapas PBR 2K (13 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`componer_showcase_texturas.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/componer_showcase_texturas.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`generar_material_test_bench_v5.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench_v5.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`generar_showcase_oxidados_y_lujo.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_showcase_oxidados_y_lujo.py) | Generador procedural headless Blender 5.2 LTS. |
| 4 | [`generar_texturas_pbr_bombero_oficial.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_texturas_pbr_bombero_oficial.py) | Pipeline Oficial de Desenvuelto UV y Texturizado PBR para Astra Hazard |
| 5 | [`generar_trimsheet_industrial.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_trimsheet_industrial.py) | Generador del Master Trim Sheet PBR (2048x2048) para Astra Hazard: Rescue Squad |
| 6 | [`modular_componer_showcase_lujo_master.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_componer_showcase_lujo_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`modular_componer_showcase_oxidados_master.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_componer_showcase_oxidados_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 8 | [`modular_generar_pbr_texturas_industriales_v2.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_pbr_texturas_industriales_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 9 | [`modular_generar_pbr_texturas_oxidadas_y_lujo.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_pbr_texturas_oxidadas_y_lujo.py) | Generador procedural headless Blender 5.2 LTS. |
| 10 | [`modular_generar_texturas_modulares.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_texturas_modulares.py) | Generador procedural headless Blender 5.2 LTS. |
| 11 | [`modular_procesar_mapas_pbr_cinematograficos.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_procesar_mapas_pbr_cinematograficos.py) | PROCESADOR CINEMATOGRÁFICO DE MAPAS PBR (2048x2048) - UNREAL ENGINE 5 |
| 12 | [`modular_sintetizar_texturas_pbr_alta_fidelidad.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_sintetizar_texturas_pbr_alta_fidelidad.py) | Generador procedural headless Blender 5.2 LTS. |
| 13 | [`ui_generar_texturas_hud.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/ui_generar_texturas_hud.py) | Generador de texturas procedurales para el HUD diegético de casco y pantalla de radar táctico A.H.R.S. |

### `generators/modular_kits_and_props/` — Kits Modulares 90 Activos, Props, Bestiario y Armas (47 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`catalogo_modulares_kit1_industrial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_kit1_industrial.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`catalogo_modulares_kit2_artdeco.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_kit2_artdeco.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`catalogo_modulares_kit3_plasma.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_kit3_plasma.py) | Generador procedural headless Blender 5.2 LTS. |
| 4 | [`catalogo_modulares_kit4_biolab.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_kit4_biolab.py) | Generador procedural headless Blender 5.2 LTS. |
| 5 | [`catalogo_modulares_kit5_habitat.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_kit5_habitat.py) | Generador procedural headless Blender 5.2 LTS. |
| 6 | [`catalogo_modulares_maestro_90.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/catalogo_modulares_maestro_90.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`componer_50_props_master.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/componer_50_props_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 8 | [`componer_peligros_30_master.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/componer_peligros_30_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 9 | [`componer_showcase_hud.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/componer_showcase_hud.py) | Generador procedural headless Blender 5.2 LTS. |
| 10 | [`generar_armory_tool_rack.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_armory_tool_rack.py) | Genera en Blender 5.2 LTS el banco de armería y soporte ranurado industrial |
| 11 | [`generar_arsenal_20_armas_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_arsenal_20_armas_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 12 | [`generar_bestiario_10_entidades_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_10_entidades_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 13 | [`generar_bestiario_maestro_showcase.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_maestro_showcase.py) | GENERADOR MAESTRO DEL BESTIARIO Y FACTORÍA SECTOR 7 - BLENDER 5.2 LTS (EEVEE) |
| 14 | [`generar_bloques_brecha_y_causalidad_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bloques_brecha_y_causalidad_oficial.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 15 | [`generar_bloques_modulares_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bloques_modulares_oficial.py) | Generador Oficial del Kit de Bloques Modulares "Rust-Bucket" (12 Piezas), |
| 16 | [`generar_camilla_tandem_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_camilla_tandem_oficial.py) | Generador de Malla 3D y Asset Modular para Unreal Engine 5: |
| 17 | [`generar_catalogo_modular_90_loteA.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteA.py) | Generador procedural headless Blender 5.2 LTS. |
| 18 | [`generar_catalogo_modular_90_loteB.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteB.py) | Generador procedural headless Blender 5.2 LTS. |
| 19 | [`generar_catalogo_modular_90_loteC.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteC.py) | Generador procedural headless Blender 5.2 LTS. |
| 20 | [`generar_catalogo_modular_90_master_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_master_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 21 | [`generar_dispositivo_muneca_y_hud.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_dispositivo_muneca_y_hud.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 22 | [`generar_hardware_mision_y_gadgets.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_mision_y_gadgets.py) | Generador procedural headless Blender 5.2 LTS. |
| 23 | [`generar_hardware_shuttle_maestro.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_shuttle_maestro.py) | Generador procedural headless Blender 5.2 LTS. |
| 24 | [`generar_hardware_tactico_expandido_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_tactico_expandido_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 25 | [`generar_herramientas_tacticas_avanzadas_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_herramientas_tacticas_avanzadas_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 26 | [`generar_lote10_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote10_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 27 | [`generar_lote1_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote1_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 28 | [`generar_lote2_herramientas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote2_herramientas.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 29 | [`generar_lote2_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote2_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 30 | [`generar_lote3_herramientas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote3_herramientas.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 31 | [`generar_lote3_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote3_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 32 | [`generar_lote4_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote4_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 33 | [`generar_lote5_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote5_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 34 | [`generar_lote6_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote6_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 35 | [`generar_lote7_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote7_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 36 | [`generar_lote8_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote8_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 37 | [`generar_lote9_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote9_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 38 | [`generar_mapas_dioramas_maestro.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_mapas_dioramas_maestro.py) | Generador procedural headless Blender 5.2 LTS. |
| 39 | [`generar_peligros_lote1_termicos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote1_termicos.py) | Generador procedural headless Blender 5.2 LTS. |
| 40 | [`generar_peligros_lote2_fluidos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote2_fluidos.py) | Generador procedural headless Blender 5.2 LTS. |
| 41 | [`generar_peligros_lote3_electricos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote3_electricos.py) | Generador procedural headless Blender 5.2 LTS. |
| 42 | [`generar_peligros_lote4_estructurales.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote4_estructurales.py) | Generador procedural headless Blender 5.2 LTS. |
| 43 | [`generar_peligros_lote5_biologicos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote5_biologicos.py) | Generador procedural headless Blender 5.2 LTS. |
| 44 | [`generar_props_interactivos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_props_interactivos.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 45 | [`generar_salas_modulares_ensambladas_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_salas_modulares_ensambladas_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 46 | [`generar_tres_arquetipos_mapas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_tres_arquetipos_mapas.py) | Generador procedural headless Blender 5.2 LTS. |
| 47 | [`generar_viga_colapso_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_viga_colapso_oficial.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |

### `exporters/` — Exportadores Automáticos FBX para Unreal Engine 5 (9 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`export_fixed_props.py`](../packages/blender-procedural-lab/exporters/export_fixed_props.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`exportar_20_armas_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_20_armas_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`exportar_30_peligros_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_30_peligros_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 4 | [`exportar_50_props_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_50_props_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 5 | [`exportar_6_hardware_tactico_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_6_hardware_tactico_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 6 | [`exportar_8_herramientas_tacticas_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_8_herramientas_tacticas_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`exportar_90_activos_modulares_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_90_activos_modulares_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 8 | [`exportar_bestiario_fbx.py`](../packages/blender-procedural-lab/exporters/exportar_bestiario_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
| 9 | [`regenerar_portales_abiertos_fbx.py`](../packages/blender-procedural-lab/exporters/regenerar_portales_abiertos_fbx.py) | Generador procedural headless Blender 5.2 LTS. |
