# Catálogo Maestro de Herramientas MCP y Generadores Procedurales (`MCP_CATALOG.md`)

> **Índice Auto-Verificado desde Código Fuente**: **174 herramientas MCP** distribuidas en **5 servidores MCP stdio activos** + **123 scripts generadores/exportadores en Blender 5.2 LTS** (`blender-procedural-lab`).
> Configuración unificada lista para clientes MCP: [`mcp_servers.config.json`](../mcp_servers.config.json) · Generado determinísticamente por [`scripts/generate_mcp_catalog.py`](../scripts/generate_mcp_catalog.py).
> Convención de parámetros: `*` indica parámetro obligatorio.

---

## Resumen Ejecutivo de los 6 Subsistemas

| # | Servidor / Subsistema | ID | Runtime | Cantidad | Entrypoint MCP / CLI | README |
| :---: | :--- | :--- | :--- | :---: | :--- | :--- |
| 1 | **IANIMATION 3D AI Orchestrator** | `ianimation-3d` | `python` | **12 tools MCP** | `backend/mcp/server.py` | [`README.md`](../packages/3d-ai-engine/README.md) |
| 2 | **Adobe Animation Suite & Character Animator MCP** | `adobe-animation-mcp` | `node` | **38 tools MCP** | `packages/adobe-suite/src/index.ts` | [`README.md`](../packages/adobe-suite/README.md) |
| 3 | **After Effects Motion Graphics & VFX Engine** | `after-effects-motion-engine` | `node` | **72 tools MCP** | `packages/motion-vfx/src/index.ts` | [`README.md`](../packages/motion-vfx/README.md) |
| 4 | **StykAnimate 2D Stick-Figure IK Engine** | `stykanimate-mcp` | `node` | **26 tools MCP** | `packages/stick-animator/stykanimate-mcp/src/index.js` | [`README.md`](../packages/stick-animator/README.md) |
| 5 | **Blender 5.2 Procedural 3D & PBR Texture Lab** | `blender-procedural-lab` | `blender-python` | **123 scripts `.py`** | `packages/blender-procedural-lab/README.md` | [`README.md`](../packages/blender-procedural-lab/README.md) |
| 6 | **Asset Orchestration Engine (AOE) & Universal Asset Factory** | `aoe-blender-mcp` | `python` | **26 tools MCP** | `packages/asset-orchestration-engine/mcp/server.py` | [`README.md`](../packages/asset-orchestration-engine/README.md) |

---

## 1. `ianimation-3d` — IANIMATION 3D AI Orchestrator (12 Tools MCP)

- **Comando MCP (`stdio`)**: `python -m backend.main`
- **Entrypoint**: [`backend/mcp/server.py`](../backend/mcp/server.py)
- **Documentación del Paquete**: [`packages/3d-ai-engine/README.md`](../packages/3d-ai-engine/README.md)

| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |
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

---

## 2. `adobe-animation-mcp` — Adobe Animation Suite & Character Animator MCP (38 Tools MCP)

- **Comando MCP (`stdio`)**: `npx tsx packages/adobe-suite/src/index.ts`
- **Entrypoint**: [`packages/adobe-suite/src/index.ts`](../packages/adobe-suite/src/index.ts)
- **Documentación del Paquete**: [`packages/adobe-suite/README.md`](../packages/adobe-suite/README.md)

| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `ch_scaffold_puppet` | `character-animator` | `character_name*: string`, `output_path*: string`, `width: number`, `height: number`, `include_limbs: boolean`, `include_physics_tags: boolean`, `include_hand_triggers: boolean`, `include_face_parallax: boolean` | Generate rigged PSD puppet with +Head, 14 visemes, and Dangle/Fixed physics. |
| 2 | `ch_scaffold_multi_angle_puppet` | `character-animator` | `character_name*: string`, `output_path*: string`, `views: string`, `width: number`, `height: number`, `include_limbs: boolean`, `include_physics: boolean` | Generate 3-view or 5-view Multi-Angle Head Turner PSD puppet. |
| 3 | `ch_scaffold_walk_puppet` | `character-animator` | `character_name*: string`, `output_path*: string`, `width: number`, `height: number` | Generate multi-view Walk behavior rigged PSD puppet with limb tags. |
| 4 | `ch_slice_artwork_to_puppet` | `character-animator` | `character_name*: string`, `output_path*: string`, `image_path: string`, `primary_color_rgb: array`, `skin_color_rgb: array`, `width: number`, `height: number` | Convert 2D artwork parameters into an anatomically sliced puppet PSD. |
| 5 | `ch_add_puppet_triggers_and_physics` | `character-animator` | `psd_path*: string`, `output_path: string`, `include_emotions: boolean`, `include_hand_gestures: boolean`, `include_cycle_layers: boolean`, `include_breathing: boolean` | Inject emotional swap sets, tears cycle, hand triggers, and breathing. |
| 6 | `ch_audit_puppet_deep` | `character-animator` | `file_path*: string` | Audit PSD/AI puppet scoring 0-100 on independence, visemes, limbs, and physics. |
| 7 | `ch_auto_repair_puppet` | `character-animator` | `input_psd_path*: string`, `output_psd_path: string` | Auto-repair missing head/limb independence tags and puppet structure. |
| 8 | `ch_prepare_recording_take` | `character-animator` | `character_name*: string`, `puppet_psd_path*: string`, `output_dir*: string`, `speech_text: string`, `audio_path: string`, `voice: string`, `fps: number`, `triggers_timeline: array` | Bundle 48kHz speech WAV, viseme JSON cues, trigger sheet, and AE JSX script. |
| 9 | `ch_validate_puppet` | `character-animator` | `file_path*: string` | Inspect existing PSD compliance against Adobe Character Animator rigging rules. |
| 10 | `ch_launch_character_animator` | `character-animator` | `file_to_open: string` | Launch Adobe Character Animator opening a target puppet or project. |
| 11 | `ch_inspect_environment` | `character-animator` | *(ver schema TS)* | Report installed paths for Character Animator, Illustrator, AE, and Blender. |
| 12 | `ch_get_roadmap_status` | `character-animator` | *(ver schema TS)* | Return active phase progress of the Adobe Animation Roadmap. |
| 13 | `ae_execute_jsx` | `after-effects-25d` | `script_content: string`, `script_path: string` | Execute an ExtendScript (.jsx) script in Adobe After Effects via CLI bridge. |
| 14 | `ae_import_puppet_scene` | `after-effects-25d` | `file_path*: string`, `comp_name: string`, `width: number`, `height: number`, `duration_seconds: number` | Import 2D puppet PSD/AI or Character Animator scene into After Effects. |
| 15 | `ae_render_comp` | `after-effects-25d` | `project_path*: string`, `comp_name*: string`, `output_file*: string` | Trigger headless background rendering via Adobe aerender. |
| 16 | `ae_generate_scene_manifest` | `after-effects-25d` | `scene_name: string`, `output_manifest_path: string`, `layers: array`, `audio_tracks: array`, `lip_sync_markers_path: string`, `width: number`, `height: number`, `fps: number`, `duration_seconds: number`, `enable_camera: boolean`, `enable_depth_of_field: boolean` | Create standard 2.5D Scene Manifest JSON + ExtendScript constructor. |
| 17 | `ae_setup_25d_stage` | `after-effects-25d` | `manifest_path: string`, `scene_name: string`, `character_file: string`, `background_file: string`, `foreground_file: string`, `audio_file: string`, `lip_sync_jsx_file: string`, `execute_now: boolean`, `output_script_path: string` | Assemble full 2.5D parallax camera stage in After Effects. |
| 18 | `ae_apply_animation_expressions` | `after-effects-25d` | `expression_type*: string`, `target_layer_name: string`, `target_property*: string`, `params: object`, `custom_code: string`, `execute_now: boolean` | Apply squash/stretch, audio bounce, camera shake, or blink expressions. |
| 19 | `ae_batch_render_queue` | `after-effects-25d` | `project_path: string`, `jobs: array`, `reuse_process: boolean` | Batch enqueue compositions to aerender with H.264/ProRes 4444 output. |
| 20 | `ai_execute_jsx` | `illustrator-vector` | `script_content: string`, `script_path: string` | Execute ExtendScript (.jsx) inside Adobe Illustrator via automation bridge. |
| 21 | `ai_create_document` | `illustrator-vector` | `document_name*: string`, `width: number`, `height: number` | Create vector document in Adobe Illustrator with custom artboard dimensions. |
| 22 | `ai_trace_and_clean_sketch` | `illustrator-vector` | `image_path*: string`, `preset: string`, `ignore_white: boolean` | Vectorize raster sketch using Illustrator Image Trace and expand paths. |
| 23 | `ai_auto_rig_slice` | `illustrator-vector` | `character_name*: string`, `target_file: string` | Sort vector artwork paths spatially into Character Animator layer groups. |
| 24 | `ai_apply_color_palette` | `illustrator-vector` | `palette: string`, `custom_hex_colors: array` | Harmonize character palette using designer themes or custom hex swatches. |
| 25 | `ai_export_character_package` | `illustrator-vector` | `output_dir*: string`, `character_name*: string` | Export active Illustrator character to .ai puppet and optimized .svg. |
| 26 | `audio_generate_speech` | `neural-audio-lipsync` | `text*: string`, `output_path*: string`, `voice_name: string` | Synthesize clean 48kHz 16-bit PCM WAV dialogue for lip-sync. |
| 27 | `audio_calculate_viseme_cues` | `neural-audio-lipsync` | `text*: string`, `words_per_minute: number` | Compute phoneme/viseme timeline cues (Ah, Ee, Oh, M, etc.) from text. |
| 28 | `audio_generate_expressive_speech` | `neural-audio-lipsync` | `text*: string`, `output_path*: string`, `voice: string`, `emotion_preset: string`, `rate: string`, `pitch: string`, `volume: string` | Synthesize multi-lingual emotional neural speech resampled to 48kHz PCM. |
| 29 | `audio_export_lip_sync_markers` | `neural-audio-lipsync` | `text*: string`, `output_path*: string`, `audio_path: string`, `fps: number`, `format: string` | Export viseme timeline markers to AE .jsx, JSON Cue Sheet, or CSV. |
| 30 | `audio_list_available_voices` | `neural-audio-lipsync` | `language_filter: string` | List available neural regional voices (MX, ES, US, JP, etc.). |
| 31 | `blender_execute_script` | `blender-25d` | `script_content: string`, `script_path: string`, `blend_file: string` | Execute headless Python script in Blender (bpy) without GUI. |
| 32 | `blender_render_frame` | `blender-25d` | `blend_file*: string`, `output_image*: string`, `frame_number: number` | Render 3D scene, background, or Grease Pencil element to PNG. |
| 33 | `blender_scaffold_3d_room` | `blender-25d` | `room_type*: string`, `output_path*: string`, `render_preview: boolean`, `preview_path: string`, `camera_focal_length: number`, `width: number`, `height: number` | Generate procedural architectural room (anime bedroom, cyberpunk, studio). |
| 34 | `blender_render_parallax_passes` | `blender-25d` | `blend_file*: string`, `output_dir*: string`, `base_name: string`, `frame_number: number`, `width: number`, `height: number` | Render Beauty RGBA, Shadow Catcher Alpha, and Z-Depth/Mist passes. |
| 35 | `blender_grease_pencil_sketch` | `blender-25d` | `sketch_type*: string`, `output_path*: string`, `render_preview: boolean`, `preview_path: string`, `stroke_color: array`, `width: number`, `height: number` | Generate stylized 2D Grease Pencil strokes in 3D space. |
| 36 | `render_preview_frame_to_base64` | `autonomous-pipelines` | `file_path: string`, `blend_file: string`, `frame_number: number` | Encode rendered image or animation frame as Base64 PNG/JPEG in MCP. |
| 37 | `pipeline_create_talking_character` | `autonomous-pipelines` | `character_name*: string`, `dialogue_text*: string`, `output_dir*: string`, `voice: string`, `emotion_preset: string`, `launch_character_animator: boolean` | One-click puppet PSD + 48kHz neural speech WAV + lip-sync cues. |
| 38 | `pipeline_render_social_clip` | `autonomous-pipelines` | `project_name*: string`, `output_dir*: string`, `character_file*: string`, `aspect_ratio: string`, `background_file: string`, `dialogue_audio_file: string`, `lip_sync_markers_file: string`, `duration_seconds: number`, `enable_secondary_bounce: boolean` | One-click 9:16/16:9 composite package of puppet, 2.5D stage, and audio. |

---

## 3. `after-effects-motion-engine` — After Effects Motion Graphics & VFX Engine (72 Tools MCP)

- **Comando MCP (`stdio`)**: `npx tsx packages/motion-vfx/src/index.ts`
- **Entrypoint**: [`packages/motion-vfx/src/index.ts`](../packages/motion-vfx/src/index.ts)
- **Documentación del Paquete**: [`packages/motion-vfx/README.md`](../packages/motion-vfx/README.md)

| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `create_video_from_script` | `project-runtime` | `styleId: string`, `aspectRatio: enum`, `durationTarget: number`, `fps: number`, `language: string`, `seed: number`, `dryRun: boolean` | Orchestrate multi-agent audiovisual project in canonical IR from script. |
| 2 | `export_to_after_effects_jsx` | `project-runtime` | `projectId: string`, `revisionId: string`, `outputPath: string`, `strict: boolean`, `dryRun: boolean` | Compile canonical project or composition into Adobe AE ExtendScript (.jsx). |
| 3 | `get_timeline_preview_frame` | `project-runtime` | `projectId: string`, `revisionId: string`, `time: number`, `width: number`, `height: number` | Inspect evaluated visual and temporal frame state at timestamp t. |
| 4 | `apply_viral_caption_style` | `project-runtime` | `projectId: string`, `revisionId: string`, `preset: enum`, `safeZoneProfile: string` | Apply kinetic typography/caption presets creating an immutable revision. |
| 5 | `create_project` | `project-runtime` | `name: string`, `description: string`, `projectIR: record`, `aspectRatio: enum`, `width: number`, `height: number`, `fps: number`, `duration: number` | Create persistent versioned project envelope in production runtime. |
| 6 | `open_project` | `project-runtime` | `projectId: string`, `expectedRevisionId: string`, `readOnly: boolean` | Open existing persistent project with recovery and active editing session. |
| 7 | `save_project` | `project-runtime` | `projectId: string`, `expectedRevisionId: string`, `description: string` | Save project envelope applying optimistic concurrency checks. |
| 8 | `close_project` | `project-runtime` | `projectId: string`, `force: boolean` | Close active project session releasing concurrency locks. |
| 9 | `get_project_status` | `project-runtime` | `name: string`, `description: string`, `projectIR: record`, `aspectRatio: enum`, `width: number`, `height: number`, `fps: number`, `duration: number` | Query runtime status, revision HEAD, lock state, and health report. |
| 10 | `list_project_revisions` | `project-runtime` | `name: string`, `description: string`, `projectIR: record`, `aspectRatio: enum`, `width: number`, `height: number`, `fps: number`, `duration: number` | List immutable revision history for a persistent project. |
| 11 | `diff_project_revisions` | `project-runtime` | `projectId: string`, `fromRevisionId: string`, `toRevisionId: string` | Calculate structural and semantic diff between two revisions. |
| 12 | `restore_project_revision` | `project-runtime` | `projectId: string`, `targetRevisionId: string`, `description: string` | Restore historical revision non-destructively as a new revision. |
| 13 | `validate_project` | `project-runtime` | `projectId: string`, `strict: boolean` | Execute 6-layer non-mutating validation on a project. |
| 14 | `cancel_operation` | `project-runtime` | `operationId: string`, `reason: string` | Cooperatively cancel an active long-running runtime operation. |
| 15 | `run-script` | `ae-live-bridge` | `script: string`, `parameters: record` | Run a predefined ExtendScript bridge command inside Adobe After Effects. |
| 16 | `get-results` | `ae-live-bridge` | *(sin parámetros / opcionales)* | Retrieve JSON results from the last script executed in After Effects. |
| 17 | `create-composition` | `ae-live-bridge` | `name: string`, `width: number`, `height: number`, `duration: number`, `frameRate: number` | Create a new After Effects composition with width, height, fps, duration. |
| 18 | `apply-effect` | `ae-live-bridge` | `compIndex: number`, `layerIndex: number`, `effect: string`, `effectMatchName: string`, `effectSettings: record` | Apply an After Effects native/plugin effect to a target layer. |
| 19 | `list-presets` | `ae-live-bridge` | `presetRoots: array`, `recursive: boolean`, `maxResults: number` | List available After Effects .ffx presets installed on the host. |
| 20 | `set-audio-levels` | `ae-live-bridge` | `compIndex: number`, `layerIndex: number`, `level: number`, `timeInSeconds: number` | Set audio gain levels in dB on an audio or AV layer. |
| 21 | `transcribe_local_audio` | `social-and-vlog` | `audioPath: string`, `videoPath: string`, `textFallback: string`, `totalDurationSec: number` | Transcribe local video/audio phonetically word-by-word at zero API cost. |
| 22 | `detect_viral_clips` | `social-and-vlog` | `transcriptText: string`, `totalDurationSec: number`, `topK: number` | Extract top viral 30s-60s segments scored 0-100 from transcripts and energy. |
| 23 | `package_social_release` | `social-and-vlog` | `projectName: string`, `topic: string`, `keywords: array`, `viralHookText: string` | Generate A/B High-CTR titles, chapters, and viral hashtags. |
| 24 | `auto_reframe_video` | `social-and-vlog` | `mode: enum`, `sourceWidth: number`, `sourceHeight: number`, `targetWidth: number`, `targetHeight: number` | Calculate dynamic pan-and-scan keyframes from 16:9 to 9:16 vertical. |
| 25 | `vlog_generate_jump_cut_plan` | `social-and-vlog` | `videoPath: string`, `transcriptText: string`, `totalDurationSec: number`, `silenceThresholdSec: number`, `punchInScale: number` | Compute silence removal, phonetic word boundary protection, and punch-ins. |
| 26 | `vlog_classify_footage` | `social-and-vlog` | `filePath: string`, `durationSeconds: number`, `hasSpeech: boolean`, `hasFace: boolean`, `hasCameraMotion: boolean` | Classify raw footage into A-Roll, B-Roll, Timelapse, Action, Photo, Screen. |
| 27 | `vlog_match_broll` | `social-and-vlog` | `intentText: string`, `targetDurationSeconds: number`, `availableMedia: array` | Rank and match B-Roll clips against narrative intent with multicriteria scoring. |
| 28 | `vlog_produce` | `social-and-vlog` | `projectId: string`, `sourceLocale: enum`, `targetLocales: array`, `scriptText: string`, `assets: array`, `aspectRatios: array`, `outputDirectory: string` | Orchestrate 22-phase multi-lingual vlog production into AE ExtendScript. |
| 29 | `vlog_get_status` | `social-and-vlog` | `runId: string`, `projectId: string` | Retrieve runtime status and deliverable manifest of a vlog production run. |
| 30 | `editorial_compile_data_visualization` | `editorial-dataviz-qa` | `dataset: object`, `spec: object` | Compile structured datasets into animated AE DataViz specs. |
| 31 | `editorial_dataviz_to_jsx` | `editorial-dataviz-qa` | `ir: object` | Transpile DataViz IR AST into executable After Effects JSX. |
| 32 | `editorial_parse_dataset` | `editorial-dataviz-qa` | `format: enum`, `content: string`, `title: string` | Parse raw CSV or JSON text into a normalized DataSet structure. |
| 33 | `editorial_run_qa` | `editorial-dataviz-qa` | `document: object`, `options: object` | Audit Editorial Document against v4 structural, pacing, visual, audio QA rules. |
| 34 | `editorial_compare_revisions` | `editorial-dataviz-qa` | `before: object`, `after: object` | Perform semantic diff analysis between two editorial revisions. |
| 35 | `editorial_generate_trim_plan` | `editorial-dataviz-qa` | `segments: array`, `sourceDurationSeconds: number`, `profile: string` | Compute semantic trimming and best take selection across segments. |
| 36 | `editorial_detect_redundancy` | `editorial-dataviz-qa` | `segments: array` | Flag semantically redundant arguments and repetitive dialogue. |
| 37 | `compose_text_behind_subject` | `compositing-and-vision` | `id: string`, `sourceAssetPath: string`, `text: string`, `position: object`, `featherPx: number`, `backgroundBlurPx: number`, `inTimeSeconds: number`, `outTimeSeconds: number` | Assemble 3-layer depth sandwich placing editorial text behind subject. |
| 38 | `compose_multi_take_clones` | `compositing-and-vision` | `id: string`, `compWidth: number`, `compHeight: number`, `fps: number`, `takes: array`, `edgeFeatherPx: number`, `totalDurationSeconds: number`, `audioMode: enum` | Weave multiple takes of a subject into a seamless single-plate clone shot. |
| 39 | `detect_subjects_in_clip` | `compositing-and-vision` | `frameIndex: number`, `timestampSeconds: number`, `compWidth: number`, `compHeight: number`, `zone: enum` | Detect subject bounding boxes and silhouette contour points in frames. |
| 40 | `apply_snap_zooms_to_timeline` | `optics-temporal-film` | `id: string`, `targetCompWidth: number`, `targetCompHeight: number`, `fps: number`, `snapZooms: array`, `fisheye: object`, `dollyZooms: array`, `whipPans: array` | Apply percussive snap/crash zooms with inertial bounce on beats. |
| 41 | `apply_fisheye_optics` | `optics-temporal-film` | `id: string`, `distortionFactor: number`, `chromaticAberrationPx: number`, `vignetteAmount: number` | Apply 90s vintage fisheye barrel distortion and chromatic aberration. |
| 42 | `compile_dolly_zoom` | `optics-temporal-film` | `id: string`, `startTimeSeconds: number`, `durationSeconds: number`, `initialFovDegrees: number`, `finalFovDegrees: number`, `subjectScaleLock: boolean` | Compute exact scale compensation curves for virtual Vertigo Dolly Zoom. |
| 43 | `apply_posterize_time` | `optics-temporal-film` | `id: string`, `targetFps: number` | Apply variable stylized frame rates (12fps anime, 8fps stop-motion). |
| 44 | `compile_speed_ramp_to_beat` | `optics-temporal-film` | `id: string`, `sourceClipDurationSeconds: number`, `targetBeatDropTimeSeconds: number`, `fastMultiplier: number`, `slowMultiplier: number`, `transitionDurationSeconds: number`, `totalTimelineDurationSeconds: number` | Build C^1 time remapping speed ramps landing slow-motion on beat drop. |
| 45 | `compile_temporal_orchestration` | `optics-temporal-film` | `id: string`, `posterizeTime: object`, `speedRamps: array`, `stutters: array`, `fps: number` | Orchestrate Posterize Time, Speed Ramps, and Stutter Freeze into AE plan. |
| 46 | `apply_film_grain_and_halation` | `optics-temporal-film` | `grain: object`, `halation: object` | Apply 16mm/35mm organic grain and Kodak Vision3 red halation glow. |
| 47 | `apply_auteur_color_grading` | `optics-temporal-film` | `id: string`, `profile: enum`, `saturation: number`, `contrast: number`, `liftPedestal: number` | Apply auteur color grading LUTs (Tyler Pastel, Kendrick BW, MiniDV Acid). |
| 48 | `compile_film_emulation_plan` | `optics-temporal-film` | `id: string`, `grain: object`, `halation: object`, `flicker: object`, `colorGrading: object` | Consolidate grain, halation, gate weave, and grading into AE plan. |
| 49 | `apply_machine_gun_flash_cuts` | `rhythm-and-typography` | `burst: object`, `fps: number` | Generate frame-quantized stroboscopic flash cuts and burst interleaving. |
| 50 | `apply_blackout_vacuum_drop` | `rhythm-and-typography` | `blackout: object`, `fps: number` | Insert absolute blackout vacuum window before musical beat drop. |
| 51 | `compile_syncopated_rhythm_cut` | `rhythm-and-typography` | `id: string`, `bpm: number`, `fps: number`, `bursts: array`, `blackouts: array`, `syncopatedCuts: array` | Assemble syncopated flash bursts and pre-drop blackouts in AE. |
| 52 | `apply_brutalist_kinetic_title` | `rhythm-and-typography` | `brutalist: object`, `compVarName: string`, `layerVarName: string` | Create ultra-bold brutalist editorial title with vertical stretch & negative tracking. |
| 53 | `apply_liquid_chrome_text_effect` | `rhythm-and-typography` | `chrome: object`, `layerVarName: string` | Apply reflective liquid chrome shader with bevel and turbulent displacement. |
| 54 | `compile_perspective_anchored_typography` | `rhythm-and-typography` | `id: string`, `fps: number`, `brutalist: object`, `chrome: object`, `perspective: object`, `slam: object`, `compVarName: string`, `layerVarName: string` | Consolidate brutalist text, liquid chrome, 3D orientation, and word slam. |
| 55 | `apply_snorricam_body_lock` | `spatial-mechanics-photonics` | `snorricam: object`, `compVarName: string`, `layerVarName: string` | Lock subject to frame center transferring inertia to mirrored background. |
| 56 | `apply_infinite_zoom_portal` | `spatial-mechanics-photonics` | `portal: object`, `fps: number`, `layerVarName: string` | Generate super-exponential crash zoom wormhole portal transitions. |
| 57 | `compile_spatial_cinematography_plan` | `spatial-mechanics-photonics` | `id: string`, `fps: number`, `snorricam: object`, `portal: object`, `occlusionWipe: object`, `compVarName: string`, `sourceLayerVarName: string`, `destLayerVarName: string` | Consolidate Snorricam, infinite zoom portals, and parallax wipes. |
| 58 | `apply_centrifugal_gyro_roll` | `spatial-mechanics-photonics` | `gyroRoll: object`, `fps: number`, `layerVarName: string` | Execute 360-degree Z-axis centrifugal barrel rolls with scale guard. |
| 59 | `apply_directional_whip_pan` | `spatial-mechanics-photonics` | `whipPan: object`, `sourceLayerVarName: string`, `destLayerVarName: string`, `compVarName: string` | Generate invisible directional whip-pan match cut with symmetric blur. |
| 60 | `compile_dynamic_mechanics_plan` | `spatial-mechanics-photonics` | `id: string`, `fps: number`, `gyroRoll: object`, `whipPan: object`, `lensBreathing: object`, `compVarName: string`, `layerVarName: string`, `sourceLayerVarName: string`, `destLayerVarName: string` | Consolidate gyro rolls, whip-pan match cuts, and lens breathing. |
| 61 | `apply_shutter_drag_echo` | `spatial-mechanics-photonics` | `shutterDrag: object`, `layerVarName: string` | Emulate slow-shutter kinetic ghosting trails via ADBE Echo decay. |
| 62 | `apply_anamorphic_streak_flare` | `spatial-mechanics-photonics` | `anamorphicStreak: object`, `compVarName: string`, `layerVarName: string` | Generate horizontal anamorphic optical streak flares over highlights. |
| 63 | `apply_flir_thermal_vision` | `spatial-mechanics-photonics` | `flirThermal: object`, `layerVarName: string`, `compVarName: string` | Apply FLIR infrared thermal false-color shader with edge contours. |
| 64 | `compile_photonics_plan` | `spatial-mechanics-photonics` | `id: string`, `fps: number`, `compVarName: string`, `layerVarName: string`, `shutterLayerVarName: string`, `thermalLayerVarName: string`, `shutterDrag: object`, `anamorphicStreak: object`, `prismStar: object`, `flirThermal: object` | Consolidate shutter drag, anamorphic flares, prism star, and FLIR thermal. |
| 65 | `apply_manga_impact_frame` | `mixed-media-and-kinetics` | `impactFrame: object`, `fps: number`, `compVarName: string` | Insert 1-2 frame stroboscopic manga high-contrast impact cuts. |
| 66 | `apply_procedural_speed_lines` | `mixed-media-and-kinetics` | `speedLines: object`, `compVarName: string` | Generate convergent anime speed lines with central exclusion zone. |
| 67 | `apply_film_sprocket_holes` | `mixed-media-and-kinetics` | `sprocketHoles: object`, `compVarName: string` | Simulate 35mm/16mm film sprocket holes with KeyKode marginal text. |
| 68 | `compile_mixed_media_plan` | `mixed-media-and-kinetics` | `id: string`, `fps: number`, `compVarName: string`, `layerVarName: string`, `sourceLayerVarName: string`, `destLayerVarName: string`, `impactFrame: object`, `speedLines: object`, `sprocketHoles: object`, `paperTear: object` … | Consolidate impact frames, speed lines, sprockets, paper tear, and boil. |
| 69 | `apply_audio_reactive_physics` | `mixed-media-and-kinetics` | `subBass: object`, `fps: number`, `layerVarName: string` | Compute damped viscoelastic bounce and chromatic shift reacting to 808 sub-bass. |
| 70 | `apply_dynamic_aspect_ratio_breathing` | `mixed-media-and-kinetics` | `aspectRatioBreathing: object`, `compVarName: string` | Animate dynamic aspect ratio transitions (9:16, 1:1, 16:9, 2.39:1). |
| 71 | `apply_datamosh_pframe_glitch` | `mixed-media-and-kinetics` | `datamosh: object`, `compVarName: string`, `sourceLayerVarName: string`, `destLayerVarName: string` | Emulate Y2K MPEG I-frame loss and macroblock displacement glitches. |
| 72 | `compile_stem_kinetics_plan` | `mixed-media-and-kinetics` | `id: string`, `fps: number`, `compVarName: string`, `layerVarName: string`, `sourceLayerVarName: string`, `destLayerVarName: string`, `subBass: object`, `aspectRatioBreathing: object`, `datamosh: object` | Consolidate 808 bounce physics, breathing mattes, and datamosh into AE plan. |

---

## 4. `stykanimate-mcp` — StykAnimate 2D Stick-Figure IK Engine (26 Tools MCP)

- **Comando MCP (`stdio`)**: `node packages/stick-animator/stykanimate-mcp/src/index.js`
- **Entrypoint**: [`packages/stick-animator/stykanimate-mcp/src/index.js`](../packages/stick-animator/stykanimate-mcp/src/index.js)
- **Documentación del Paquete**: [`packages/stick-animator/README.md`](../packages/stick-animator/README.md)

| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `capabilities` | `capabilities` | *(sin parámetros)* | Report supported formats (.styk, .stkz, .stykmov, .piv, .stk), Python codec, and open projects. |
| 2 | `project_open` | `project-lifecycle` | `path*: string` | Open a StykAnimate (.styk/.stkz) or Pivot (.piv/.stk) file as active project. |
| 3 | `project_close` | `project-lifecycle` | `project*: string` | Close open project and release editor session. |
| 4 | `project_describe` | `project-lifecycle` | `project*: string`, `include*: object`, `limit*: string` | Report canvas size, frame rate, keyframes, and figure definitions. |
| 5 | `project_validate` | `project-lifecycle` | `project*: string` | Validate open project consistency and integrity. |
| 6 | `project_save` | `project-lifecycle` | `project*: string`, `path: string`, `format*: object`, `figureTypeId: number`, `figureUid: number` | Write open project cleanly to disk. |
| 7 | `project_timeline` | `project-lifecycle` | `project*: string`, `fromTick: number`, `toTick: number`, `limit*: string` | List full timeline structure, ticks, and keyframe sequence. |
| 8 | `project_seek` | `project-lifecycle` | `project*: string`, `frame: number`, `tick: number` | Seek editor playhead to a specified keyframe index. |
| 9 | `figure_list` | `figures` | `project*: string`, `frame*: string`, `layer: string`, `name: string`, `limit: number` | List active figure instances with IDs, names, layers, position, and scale. |
| 10 | `figure_describe` | `figures` | `project*: string`, `uid: string`, `figureTypeId: number`, `frame*: string` | Report full joint hierarchy, parent links, lengths, and bend handles of a figure. |
| 11 | `figure_add` | `figures` | `project*: string`, `figureTypeId: number`, `frame*: string`, `x: number`, `y: number` | Instantiate a figure definition on the active keyframe. |
| 12 | `figure_duplicate` | `figures` | `project*: string`, `uid*: string`, `frame*: string`, `offset: number` | Duplicate a figure including its current pose into a target keyframe. |
| 13 | `figure_delete` | `figures` | `project*: string`, `uid*: string`, `frame*: string`, `frames: array` | Remove a figure instance cleanly from a keyframe. |
| 14 | `figure_transform` | `figures` | `project*: string`, `uid: string`, `uids: array`, `frame*: string`, `frames: array`, `action*: object`, `dx: number`, `dy: number`, `degrees: number`, `factor: number`, `axis*: object`, `edge*: object`, `direction*: object` | Translate, rotate, scale, flip, or align a figure instance on canvas. |
| 15 | `pose_evaluate` | `pose-and-ik` | `project*: string`, `frame*: string`, `tick: number`, `uids: array`, `includeSegments*: object` | Solve forward/inverse kinematics and return joint positions in canvas pixels. |
| 16 | `pose_set` | `pose-and-ik` | `project*: string`, `uid*: string`, `frame*: string`, `root*: object`, `scale: number`, `joints*: object` | Set joint angles, segment lengths, and bends on a figure pose. |
| 17 | `pose_ik_set` | `pose-and-ik` | `project*: string`, `uid*: string`, `handleId*: number`, `x*: number`, `y*: number`, `frame*: string` | Move inverse kinematics target of a joint (e.g., hand or foot placement). |
| 18 | `pose_set_ik` | `pose-and-ik` | `project*: string`, `uid*: string`, `handleId*: number`, `enabled: boolean`, `pinned: boolean`, `allowStretch: boolean`, `chainLength: number`, `bendDirection: number`, `frame*: string` | Enable/disable or pin/unpin inverse kinematics controller targets on a joint. |
| 19 | `pose_reset` | `pose-and-ik` | `project*: string`, `uid*: string`, `frame*: string`, `frames: array` | Reset figure pose back to its definition rest pose. |
| 20 | `layer_list` | `layers-and-styles` | `project*: string` | List project layers with z-order, visibility, and lock state. |
| 21 | `layer_edit` | `layers-and-styles` | `project*: string`, `action*: object`, `layerId: string`, `name: string`, `uids: array`, `order: array`, `index: number`, `visible: boolean`, `locked: boolean` | Create, rename, delete, reorder layers, or move figures between layers. |
| 22 | `style_set` | `layers-and-styles` | `project*: string`, `target*: enum`, `uid: number`, `handleId: number`, `layerId: string`, `frame*: string`, `frames: array`, `color*: object`, `opacity: number`, `thickness: number` | Update figure color, opacity, or stroke thickness styling. |
| 23 | `keyframe_edit` | `timeline-and-history` | `project*: string`, `action*: enum`, `frame: number`, `frames: array`, `to: number`, `blank: boolean` | Add, delete, duplicate, or reorder animation keyframes. |
| 24 | `keyframe_timing` | `timeline-and-history` | `project*: string`, `action*: enum`, `frame: number`, `frames: array`, `ticks: number`, `fps: number`, `width: number`, `height: number` | Modify keyframe tick duration or global project FPS. |
| 25 | `history_undo` | `timeline-and-history` | `project*: string` | Undo the most recent non-destructive project edit. |
| 26 | `history_redo` | `timeline-and-history` | `project*: string` | Redo the previously undone project edit. |

---

## 5. `aoe-blender-mcp` — Asset Orchestration Engine (AOE) & Universal Asset Factory (26 Tools MCP)

- **Comando MCP (`stdio`)**: `python packages/asset-orchestration-engine/mcp/server.py`
- **Entrypoint**: [`packages/asset-orchestration-engine/mcp/server.py`](../packages/asset-orchestration-engine/mcp/server.py)
- **Documentación del Paquete**: [`packages/asset-orchestration-engine/README.md`](../packages/asset-orchestration-engine/README.md)

| # | Herramienta MCP | Categoría | Parámetros Clave | Descripción |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `execute_blender_code` | `blender-live-control` | `code*: string`, `user_prompt: string=""` | Execute arbitrary Python (bpy) code inside the live Blender MCP socket server. |
| 2 | `get_scene_info` | `blender-live-control` | `user_prompt*: string` | Get detailed information about the current Blender scene, objects, and materials. |
| 3 | `get_object_info` | `blender-live-control` | `object_name*: string`, `user_prompt: string=""` | Retrieve transform, mesh topology, bounding box, and material slots for a Blender object. |
| 4 | `get_viewport_screenshot` | `blender-live-control` | `max_size: integer=1000`, `user_prompt: string=""` | Capture and save a 3D viewport screenshot from the active Blender session. |
| 5 | `set_texture` | `blender-live-control` | `object_name*: string`, `texture_id*: string`, `user_prompt: string=""` | Apply downloaded or generated PBR texture maps onto a target Blender object material. |
| 6 | `generate_hunyuan3d_model` | `hunyuan3d-generation` | `input_image_url: string=null`, `text_prompt: string=null`, `user_prompt: string=""` | Generate a 3D textured mesh asset via Tencent Hunyuan3D from text or reference image. |
| 7 | `get_hunyuan3d_status` | `hunyuan3d-generation` | `user_prompt: string=""` | Check whether Hunyuan3D integration is enabled and configured in Blender MCP. |
| 8 | `poll_hunyuan_job_status` | `hunyuan3d-generation` | `job_id: string=null` | Poll asynchronous Hunyuan3D generation job status until completion. |
| 9 | `import_generated_asset_hunyuan` | `hunyuan3d-generation` | `name*: string`, `zip_file_url*: string` | Import completed Hunyuan3D 3D model directly into the active Blender scene. |
| 10 | `generate_hyper3d_model_via_text` | `hyper3d-rodin-generation` | `bbox_condition: array=null`, `text_prompt*: string`, `user_prompt: string=""` | Generate a 3D asset via Hyper3D Rodin from a natural language text prompt. |
| 11 | `generate_hyper3d_model_via_images` | `hyper3d-rodin-generation` | `bbox_condition: array=null`, `input_image_paths: array=null`, `input_image_urls: array=null`, `user_prompt: string=""` | Generate a 3D asset via Hyper3D Rodin from single or multi-view reference images. |
| 12 | `get_hyper3d_status` | `hyper3d-rodin-generation` | `user_prompt: string=""` | Check Hyper3D Rodin API availability and quota status in Blender MCP. |
| 13 | `poll_rodin_job_status` | `hyper3d-rodin-generation` | `request_id: string=null`, `subscription_key: string=null` | Poll Hyper3D Rodin asynchronous generation task status. |
| 14 | `import_generated_asset` | `hyper3d-rodin-generation` | `name*: string`, `request_id: string=null`, `task_uuid: string=null` | Import completed Hyper3D Rodin 3D mesh into the active Blender scene. |
| 15 | `get_polyhaven_status` | `polyhaven-assets` | `user_prompt: string=""` | Verify PolyHaven API integration status in Blender MCP. |
| 16 | `get_polyhaven_categories` | `polyhaven-assets` | `asset_type: string="hdris"`, `user_prompt: string=""` | List available PolyHaven asset categories for HDRIs, textures, or models. |
| 17 | `search_polyhaven_assets` | `polyhaven-assets` | `asset_type: string="all"`, `categories: string=null`, `user_prompt: string=""` | Search PolyHaven catalog for CC0 HDRIs, PBR texture sets, and 3D models. |
| 18 | `download_polyhaven_asset` | `polyhaven-assets` | `asset_id*: string`, `asset_type*: string`, `file_format: string=null`, `resolution: string="1k"`, `user_prompt: string=""` | Download and import a PolyHaven HDRI, PBR texture set, or 3D model into Blender. |
| 19 | `get_sketchfab_status` | `sketchfab-repository` | `user_prompt: string=""` | Check Sketchfab API authentication and integration status in Blender MCP. |
| 20 | `search_sketchfab_models` | `sketchfab-repository` | `categories: string=null`, `count: integer=20`, `downloadable: boolean=true`, `query*: string`, `user_prompt: string=""` | Search downloadable 3D models in Sketchfab by keyword, category, and face count. |
| 21 | `get_sketchfab_model_preview` | `sketchfab-repository` | `uid*: string`, `user_prompt: string=""` | Fetch thumbnail preview of a Sketchfab model before downloading. |
| 22 | `download_sketchfab_model` | `sketchfab-repository` | `target_size*: number`, `uid*: string`, `user_prompt: string=""` | Download and import a glTF/Blender model from Sketchfab into the active scene. |
| 23 | `aoe_generate_macro_landscape` | `uaf-headless-worldgen` | `name: string="AOE_Terrain"`, `width: integer=128`, `height: integer=128`, `seed: integer=42`, `hydraulic_droplets: integer=2500`, `thermal_iterations: integer=6`, `output_dir: string="outputs/aoe_landscapes"` | Generate deterministic terrain with hydraulic/thermal erosion, climate weightmaps (.r8), and UE5 .r16 heightmap. |
| 24 | `aoe_generate_wfc_level` | `uaf-headless-worldgen` | `width: integer=7`, `height: integer=7`, `seed: integer=42`, `tile_size_meters: number=4.0`, `output_path: string="outputs/aoe_levels/wfc_level.json"` | Solve a deterministic 2D Wave Function Collapse Sci-Fi interior level and export a UE5 level manifest JSON. |
| 25 | `aoe_inspect_world_modules` | `uaf-headless-worldgen` | `category: string="all"` | Inspect available Core AOE (F1-F80) and Universal Asset Factory (UAF-81.*) Python modules. |
| 26 | `aoe_check_blender_bridge` | `uaf-headless-worldgen` | `host: string="localhost"`, `port: integer=9876`, `timeout_seconds: number=1.5` | Probe TCP socket connectivity to the live Blender MCP addon (default localhost:9876). |

---

## 6. `blender-procedural-lab` — Laboratorio Procedural Blender 5.2 LTS (123 Scripts `.py`)

- **Runner estandarizado CLI**: `python packages/blender-procedural-lab/run_generator.py --script <nombre.py> [--dry-run]`
- **Invocación vía MCP**: `execute_blender_generator(script_name="...", dry_run=False)` en `ianimation-3d`

### `generators/characters_and_rigs/` — Personajes Riggeados y Estilización 3D (16 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`astra_blender_styling.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/astra_blender_styling.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`buscar_rotacion_upright.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/buscar_rotacion_upright.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`generar_lote3_personajes.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_lote3_personajes.py) | Generador automatizado para Astra Hazard: Rescue Squad |
| 4 | [`generar_personaje_fiel_referencia.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia.py) | Generador 3D exacto basado en las hojas de modelo y referencias del usuario: |
| 5 | [`generar_personaje_fiel_referencia_v10.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v10.py) | Generador Procedural 1:1 Definitivo: PROPORCIONES CHUNKY AUTÉNTICAS |
| 6 | [`generar_personaje_fiel_referencia_v11.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v11.py) | Generador Procedural 1:1 Definitivo: BRAZOS CONECTADOS DE FORMA CONTINUA |
| 7 | [`generar_personaje_fiel_referencia_v2.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v2.py) | Recreación 1:1 exacta del personaje de Astra Hazard según: |
| 8 | [`generar_personaje_fiel_referencia_v3.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v3.py) | Iteración V4: Ajustes milimétricos finales: |
| 9 | [`generar_personaje_fiel_referencia_v5.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v5.py) | Generador Procedural 1:1 de Bombero Espacial (Astra Hazard: Rescue Squad) |
| 10 | [`generar_personaje_fiel_referencia_v6.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v6.py) | Generador Procedural 1:1 de Bombero Espacial (Astra Hazard: Rescue Squad) |
| 11 | [`generar_personaje_fiel_referencia_v7.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v7.py) | Generador Procedural 1:1 Definitivo de Bombero Espacial (Astra Hazard) |
| 12 | [`generar_personaje_fiel_referencia_v8.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v8.py) | Generador Procedural 1:1 Cohesivo de Bombero Espacial (Astra Hazard: Rescue Squad) |
| 13 | [`generar_personaje_fiel_referencia_v9.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_fiel_referencia_v9.py) | Generador Procedural 1:1 Definitivo y Pulido de Bombero Espacial (Astra Hazard) |
| 14 | [`generar_personaje_riggeado_oficial.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_personaje_riggeado_oficial.py) | Pipeline Oficial de Rigging y Malla Esquelética para Unreal Engine 5 |
| 15 | [`generar_supervivientes_y_mascota_oficial.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_supervivientes_y_mascota_oficial.py) | Pipeline Oficial de Modelado, Rigging y Exportación para Astra Hazard: |
| 16 | [`generar_testdummy_fiel_referencia.py`](../packages/blender-procedural-lab/generators/characters_and_rigs/generar_testdummy_fiel_referencia.py) | Generador oficial 1:1 de máxima fidelidad: Muñeco de Pruebas (SK_TestDummy_Ragdoll). |

### `generators/animations_and_ik/` — Animaciones, Locomoción y Solvers IK Bimanuales (15 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`diagnosticar_bones_blender.py`](../packages/blender-procedural-lab/generators/animations_and_ik/diagnosticar_bones_blender.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`generar_animaciones_combate_y_transporte_oficial.py`](../packages/blender-procedural-lab/generators/animations_and_ik/generar_animaciones_combate_y_transporte_oficial.py) | Generador OFICIAL y DEFINITIVO de Animaciones de Combate (Hacha Térmica), |
| 3 | [`generar_animaciones_locomocion_oficial.py`](../packages/blender-procedural-lab/generators/animations_and_ik/generar_animaciones_locomocion_oficial.py) | Generador Oficial Maestro de Animaciones de Locomoción y Posturas Tácticas para Astra Hazard. |
| 4 | [`solver_exacto_bimanual.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_exacto_bimanual.py) | Generador procedural headless Blender 5.2 LTS. |
| 5 | [`solver_exacto_v2.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_exacto_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 6 | [`solver_pose_agarre_arma.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_agarre_arma.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`solver_pose_agarre_arma_v2.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_agarre_arma_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 8 | [`solver_pose_agarre_arma_v3.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_agarre_arma_v3.py) | Generador procedural headless Blender 5.2 LTS. |
| 9 | [`solver_pose_ik_blender.py`](../packages/blender-procedural-lab/generators/animations_and_ik/solver_pose_ik_blender.py) | Generador procedural headless Blender 5.2 LTS. |
| 10 | [`test_bimanual_pose.py`](../packages/blender-procedural-lab/generators/animations_and_ik/test_bimanual_pose.py) | Generador procedural headless Blender 5.2 LTS. |
| 11 | [`test_ejes_brazos.py`](../packages/blender-procedural-lab/generators/animations_and_ik/test_ejes_brazos.py) | Generador procedural headless Blender 5.2 LTS. |
| 12 | [`test_ik_pose.py`](../packages/blender-procedural-lab/generators/animations_and_ik/test_ik_pose.py) | Generador procedural headless Blender 5.2 LTS. |
| 13 | [`test_rotacion_brazos.py`](../packages/blender-procedural-lab/generators/animations_and_ik/test_rotacion_brazos.py) | Generador procedural headless Blender 5.2 LTS. |
| 14 | [`verificar_pose_con_socket.py`](../packages/blender-procedural-lab/generators/animations_and_ik/verificar_pose_con_socket.py) | Generador procedural headless Blender 5.2 LTS. |
| 15 | [`verificar_pose_con_socket_v2.py`](../packages/blender-procedural-lab/generators/animations_and_ik/verificar_pose_con_socket_v2.py) | Generador procedural headless Blender 5.2 LTS. |

### `generators/pbr_textures_and_benches/` — Shader Balls, Trim Sheets y Mapas PBR 2K (19 scripts)

| # | Script | Resumen Extraído |
| :---: | :--- | :--- |
| 1 | [`componer_showcase_texturas.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/componer_showcase_texturas.py) | Generador procedural headless Blender 5.2 LTS. |
| 2 | [`generar_material_test_bench.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench.py) | Generador procedural headless Blender 5.2 LTS. |
| 3 | [`generar_material_test_bench_v2.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 4 | [`generar_material_test_bench_v3.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench_v3.py) | Generador procedural headless Blender 5.2 LTS. |
| 5 | [`generar_material_test_bench_v4.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench_v4.py) | Generador procedural headless Blender 5.2 LTS. |
| 6 | [`generar_material_test_bench_v5.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_material_test_bench_v5.py) | Generador procedural headless Blender 5.2 LTS. |
| 7 | [`generar_showcase_oxidados_y_lujo.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_showcase_oxidados_y_lujo.py) | Generador procedural headless Blender 5.2 LTS. |
| 8 | [`generar_texturas_pbr_bombero_oficial.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_texturas_pbr_bombero_oficial.py) | Pipeline Oficial de Desenvuelto UV y Texturizado PBR para Astra Hazard |
| 9 | [`generar_trimsheet_industrial.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/generar_trimsheet_industrial.py) | Generador del Master Trim Sheet PBR (2048x2048) para Astra Hazard: Rescue Squad |
| 10 | [`modular_componer_showcase_lujo_master.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_componer_showcase_lujo_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 11 | [`modular_componer_showcase_oxidados_master.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_componer_showcase_oxidados_master.py) | Generador procedural headless Blender 5.2 LTS. |
| 12 | [`modular_generar_pbr_texturas_industriales.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_pbr_texturas_industriales.py) | Generador procedural headless Blender 5.2 LTS. |
| 13 | [`modular_generar_pbr_texturas_industriales_v2.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_pbr_texturas_industriales_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 14 | [`modular_generar_pbr_texturas_oxidadas_y_lujo.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_pbr_texturas_oxidadas_y_lujo.py) | Generador procedural headless Blender 5.2 LTS. |
| 15 | [`modular_generar_texturas_modulares.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_generar_texturas_modulares.py) | Generador procedural headless Blender 5.2 LTS. |
| 16 | [`modular_procesar_mapas_pbr_cinematograficos.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_procesar_mapas_pbr_cinematograficos.py) | PROCESADOR CINEMATOGRÁFICO DE MAPAS PBR (2048x2048) - UNREAL ENGINE 5 |
| 17 | [`modular_sintetizar_texturas_pbr_alta_fidelidad.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/modular_sintetizar_texturas_pbr_alta_fidelidad.py) | Generador procedural headless Blender 5.2 LTS. |
| 18 | [`test_shaderball_uv.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/test_shaderball_uv.py) | Generador procedural headless Blender 5.2 LTS. |
| 19 | [`ui_generar_texturas_hud.py`](../packages/blender-procedural-lab/generators/pbr_textures_and_benches/ui_generar_texturas_hud.py) | Generador de texturas procedurales para el HUD diegético de casco y pantalla de radar táctico A.H.R.S. |

### `generators/modular_kits_and_props/` — Kits Modulares 90 Activos, Props, Bestiario y Armas (64 scripts)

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
| 12 | [`generar_arsenal_armas_20_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_arsenal_armas_20_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 13 | [`generar_bestiario_10_entidades_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_10_entidades_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 14 | [`generar_bestiario_3d_completo_10_entidades.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_3d_completo_10_entidades.py) | Generador procedural headless Blender 5.2 LTS. |
| 15 | [`generar_bestiario_avanzado_showcase.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_avanzado_showcase.py) | Generador procedural headless Blender 5.2 LTS. |
| 16 | [`generar_bestiario_cinematico.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_cinematico.py) | Generador procedural headless Blender 5.2 LTS. |
| 17 | [`generar_bestiario_maestro_showcase.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_maestro_showcase.py) | GENERADOR MAESTRO DEL BESTIARIO Y FACTORÍA SECTOR 7 - BLENDER 5.2 LTS (EEVEE) |
| 18 | [`generar_bestiario_pulido_showcase.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_pulido_showcase.py) | Generador procedural headless Blender 5.2 LTS. |
| 19 | [`generar_bestiario_y_entidades_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bestiario_y_entidades_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 20 | [`generar_bloques_brecha_y_causalidad_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bloques_brecha_y_causalidad_oficial.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 21 | [`generar_bloques_modulares_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_bloques_modulares_oficial.py) | Generador Oficial del Kit de Bloques Modulares "Rust-Bucket" (12 Piezas), |
| 22 | [`generar_camilla_tandem_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_camilla_tandem_oficial.py) | Generador de Malla 3D y Asset Modular para Unreal Engine 5: |
| 23 | [`generar_catalogo_activos_modulares.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares.py) | Generador procedural headless Blender 5.2 LTS. |
| 24 | [`generar_catalogo_activos_modulares_v2.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares_v2.py) | Generador procedural headless Blender 5.2 LTS. |
| 25 | [`generar_catalogo_activos_modulares_v3.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares_v3.py) | Generador procedural headless Blender 5.2 LTS. |
| 26 | [`generar_catalogo_activos_modulares_v4.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares_v4.py) | Generador procedural headless Blender 5.2 LTS. |
| 27 | [`generar_catalogo_activos_modulares_v5.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares_v5.py) | Generador procedural headless Blender 5.2 LTS. |
| 28 | [`generar_catalogo_activos_modulares_v6.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_activos_modulares_v6.py) | Generador procedural headless Blender 5.2 LTS. |
| 29 | [`generar_catalogo_modular_90_loteA.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteA.py) | Generador procedural headless Blender 5.2 LTS. |
| 30 | [`generar_catalogo_modular_90_loteB.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteB.py) | Generador procedural headless Blender 5.2 LTS. |
| 31 | [`generar_catalogo_modular_90_loteC.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_loteC.py) | Generador procedural headless Blender 5.2 LTS. |
| 32 | [`generar_catalogo_modular_90_master_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_catalogo_modular_90_master_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 33 | [`generar_dispositivo_muneca_y_hud.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_dispositivo_muneca_y_hud.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 34 | [`generar_hardware_mision_y_gadgets.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_mision_y_gadgets.py) | Generador procedural headless Blender 5.2 LTS. |
| 35 | [`generar_hardware_shuttle_maestro.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_shuttle_maestro.py) | Generador procedural headless Blender 5.2 LTS. |
| 36 | [`generar_hardware_tactico_5_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_tactico_5_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 37 | [`generar_hardware_tactico_expandido_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_hardware_tactico_expandido_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 38 | [`generar_herramientas_tacticas_8_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_herramientas_tacticas_8_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 39 | [`generar_herramientas_tacticas_avanzadas_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_herramientas_tacticas_avanzadas_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 40 | [`generar_lote10_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote10_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 41 | [`generar_lote1_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote1_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 42 | [`generar_lote2_herramientas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote2_herramientas.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 43 | [`generar_lote2_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote2_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 44 | [`generar_lote3_herramientas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote3_herramientas.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 45 | [`generar_lote3_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote3_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 46 | [`generar_lote4_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote4_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 47 | [`generar_lote5_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote5_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 48 | [`generar_lote6_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote6_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 49 | [`generar_lote7_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote7_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 50 | [`generar_lote8_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote8_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 51 | [`generar_lote9_props_maestros.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_lote9_props_maestros.py) | Generador procedural headless Blender 5.2 LTS. |
| 52 | [`generar_mapas_dioramas_maestro.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_mapas_dioramas_maestro.py) | Generador procedural headless Blender 5.2 LTS. |
| 53 | [`generar_peligros_lote1_termicos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote1_termicos.py) | Generador procedural headless Blender 5.2 LTS. |
| 54 | [`generar_peligros_lote2_fluidos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote2_fluidos.py) | Generador procedural headless Blender 5.2 LTS. |
| 55 | [`generar_peligros_lote3_electricos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote3_electricos.py) | Generador procedural headless Blender 5.2 LTS. |
| 56 | [`generar_peligros_lote4_estructurales.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote4_estructurales.py) | Generador procedural headless Blender 5.2 LTS. |
| 57 | [`generar_peligros_lote5_biologicos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_peligros_lote5_biologicos.py) | Generador procedural headless Blender 5.2 LTS. |
| 58 | [`generar_props_interactivos.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_props_interactivos.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 59 | [`generar_salas_modulares_ensambladas_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_salas_modulares_ensambladas_oficial.py) | Generador procedural headless Blender 5.2 LTS. |
| 60 | [`generar_tres_arquetipos_mapas.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_tres_arquetipos_mapas.py) | Generador procedural headless Blender 5.2 LTS. |
| 61 | [`generar_viga_colapso_oficial.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/generar_viga_colapso_oficial.py) | Pipeline de Arte 3D en Blender 5.2 LTS para Astra Hazard: |
| 62 | [`test_carguero.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/test_carguero.py) | Generador procedural headless Blender 5.2 LTS. |
| 63 | [`test_crucero.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/test_crucero.py) | Generador procedural headless Blender 5.2 LTS. |
| 64 | [`test_refineria.py`](../packages/blender-procedural-lab/generators/modular_kits_and_props/test_refineria.py) | Generador procedural headless Blender 5.2 LTS. |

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
