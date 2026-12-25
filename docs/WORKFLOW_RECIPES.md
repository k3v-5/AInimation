# Recetas de Flujo de Trabajo Multi-Motor (`WORKFLOW_RECIPES.md`)

Esta guía describe **6 flujos de producción end-to-end** actualizados a la **Consolidación v2 (40 herramientas MCP, cero `--legacy-tools`)**, listos para ser ejecutados directamente por agentes de IA combinando los distintos subsistemas del monorepo `IANIMATION`.

---

## Receta 1: Imagen Conceptual 2D $\to$ Personaje 3D Articulado Cero-Deformación + Render MP4

**Objetivo**: Convertir una ilustración o fotografía conceptual (con casco, rostro o accesorios rígidos) en un personaje 3D watertight animado en caminata bípeda o danza con **0% de deformación elástica** ([`GEMINI.md`](../GEMINI.md) §7).

**Subsistemas**: `ianimation-3d` ([`backend/`](../backend/), [`scripts/`](../scripts/))

1. **Diagnóstico de Entorno**: Invocar `monorepo_inspect(action="health")` en `ianimation-3d` para confirmar Python, Blender 5.2 y FFmpeg.
2. **Análisis Rítmico (si hay música)**: Invocar `analyze_audio(audio_path="...")` para extraer `bpm` y `beat_timestamps`.
3. **Reconstrucción Volumétrica 3D & Rigging**:
   - Invocar `image_to_3d(image_path="inputs/...", provider="volumetric_relief", texture_resolution=2048)` para generar la malla `.glb`/`.obj` con mapas PBR.
   - Invocar `auto_rig(mesh_path="...", skeleton_type="ue5_mannequin")` (o `"mixamo"` para 21 huesos).
4. **Estandarización Watertight y Prop Rígido $SE(3)$**:
   - Usar [`backend/ai/modular_articulation.py`](../backend/ai/modular_articulation.py) o la plantilla [`scripts/build_clean_watertight_ragdoll.py`](../scripts/build_clean_watertight_ragdoll.py): soldar triángulos neurales, sellar bucles abiertos con `holes_fill` y vincular cabeza/hacha con peso $w = 1.0$ sin pesos cruzados ($\sigma^2 < 10^{-10}$).
5. **Ensamblado, Render y Validación Cero-Falsos-Positivos**:
   - Invocar `build_scene(scene_config=..., engine="blender")` y `render_video(scene_path="...", output_path="...", engine="blender")`.
   - Verificar con `C:\Python314\python.exe -m pytest tests/backend/test_animation_visual_integrity.py -v` e inspeccionar visualmente los PNG con `read_file`.

---

## Receta 2: Personaje Hablante 2D Multi-Ángulo en Character Animator + Composición 2.5D en After Effects

**Objetivo**: Crear una cápsula vertical (9:16) o escena 16:9 con marioneta `.psd` riggeada, voz neural expresiva con lip-sync y escenario 2.5D sin abrir manualmente Photoshop.

**Subsistemas**: `adobe-animation-mcp` (`packages/adobe-suite/`) $\to$ `after-effects-motion-engine` (`packages/motion-vfx/`)

1. **Auditoría del Entorno**: Llamar `adobe_diagnostics(action="environment")` para validar rutas locales de Adobe Character Animator, Illustrator y After Effects.
2. **Generación Autónoma de Marioneta + Voz Neural + Lip-Sync**:
   - En un paso: `adobe_pipeline_produce(pipeline="talking_character", character_name="...", dialogue_text="...", output_dir="...")`.
   - O granularmente:
     - `adobe_puppet_build(mode="multi_angle", ...)` y `adobe_puppet_build(mode="add_triggers_physics", ...)`
     - `adobe_voice_lipsync(action="synthesize_speech", emotion_preset="...", ...)` + `adobe_voice_lipsync(action="export_markers", format="jsx", ...)`
     - Validar el `.psd` con `adobe_puppet_doctor(action="audit", file_path="...")` (objetivo $\ge 90/100$) y reparar automáticamente con `action="repair"` si hiciera falta.
3. **Escenario 2.5D y Post-Procesado VFX**:
   - Montar el escenario en After Effects con `adobe_25d_stage(action="setup_stage", ...)` y `adobe_25d_stage(action="apply_expression", ...)`.
   - Aplicar tipografía editorial brutalista TIME Style y etalonaje fílmico desde `after-effects-motion-engine` vía `ae_vfx_film_rhythm_type(action="brutalist_title", ...)` y `ae_vfx_film_rhythm_type(action="film_grain_halation", ...)`.
   - Renderizar con `adobe_25d_stage(action="render_comp", ...)` e inspeccionar el resultado en Base64 vía `adobe_diagnostics(action="preview_base64", file_path="...")`.

---

## Receta 3: Edición Beat-Sync & VFX Cinematográfico para After Effects desde Audio/Guion

**Objetivo**: Producir un video editorial estilo *TIME Poster* con cortes al ritmo de la música, speed ramps, texto detrás del sujeto y exportación lista para render en After Effects.

**Subsistema**: `after-effects-motion-engine` (`packages/motion-vfx/`)

1. **Creación e Ingesta de Proyecto**:
   - `ae_project(action="create", payload={...})`
   - Opcionalmente `ae_social_clips(action="transcribe_audio", payload={...})` o `ae_vlog_pipeline(action="produce", payload={...})`.
2. **Detección de Sujetos y Profundidad 2.5D**:
   - `ae_compositing(action="detect_subjects", payload={...})` y `ae_compositing(action="text_behind_subject", payload={...})` respetando [`packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md`](../packages/motion-vfx/docs/USER_DESIGN_PREFERENCES.md).
3. **Orquestación de Óptica, Tiempo, Fotónica y Mixed-Media**:
   - `ae_vfx_optics_temporal(action="speed_ramp"|"snap_zooms"|"dolly_zoom", payload={...})`
   - `ae_vfx_film_rhythm_type(action="typography_plan"|"film_plan"|"rhythm_plan", payload={...})`
   - `ae_vfx_camera_photonics(action="photonics_plan"|"spatial_plan"|"mechanics_plan", payload={...})`
   - `ae_vfx_mixed_kinetics(action="mixed_media_plan"|"stem_kinetics_plan", payload={...})`
4. **QA y Compilación a ExtendScript**:
   - `ae_editorial_qa(action="run_qa", payload={...})` y `ae_project(action="validate", payload={...})`.
   - `ae_video_orchestrate(action="export_jsx", payload={...})` o ejecución viva con `ae_live_bridge(action="run_script", payload={...})`.

---

## Receta 4: Coreografía 2D de Stick-Figures con Cinemática Inversa (IK) $\to$ HTML5 / MP4

**Objetivo**: Crear una secuencia de combate o acrobacia de figuras articuladas con pies firmes al suelo y manos guiadas por IK, sin GPU ni navegador.

**Subsistema**: `stykanimate-mcp` (`packages/stick-animator/`)

1. **Inspección de Capacidades y Apertura**:
   - `styk_capabilities()` y `styk_project(action="open", params={"path": "packages/stick-animator/examples/cyber_samurai.styk"})`.
2. **Escena y Capas**:
   - `styk_figure(action="list", params={...})`, `styk_figure(action="describe", params={...})` y `styk_layer_style(action="layer_list", params={...})`.
   - Añadir o duplicar actores con `styk_figure(action="add"|"duplicate", params={...})`.
3. **Posado con IK y Keyframes**:
   - Configurar pines y mover efectores IK con `styk_pose(action="ik_config", params={...})` y `styk_pose(action="ik_move", params={...})`, o rotar segmentos con `styk_pose(action="set", params={...})`.
   - Comprobar coordenadas exactas en píxeles con `styk_pose(action="evaluate", params={...})`.
   - Editar fotogramas clave y tiempos con `styk_timeline(action="keyframe_edit"|"keyframe_timing", params={...})` y guardar con `styk_project(action="save", params={...})`.
4. **Exportación a Video / Web**: Ejecutar [`packages/stick-animator/cli/export-html.js`](../packages/stick-animator/cli/export-html.js) o [`packages/stick-animator/cli/render_mp4.py`](../packages/stick-animator/cli/render_mp4.py).

---

## Receta 5: Banco Procedural PBR + Kit Modular 3D en Blender $\to$ Escena en Unreal Engine 5

**Objetivo**: Sintetizar mapas PBR físicos 2K, validar materiales sobre Shader Balls en estudio 3 puntos, exportar activos FBX y ensamblar una secuencia cinemática en UE5.

**Subsistemas**: `blender-procedural-lab` (`packages/blender-procedural-lab/`) + `ianimation-3d` (`backend/`)

1. **Descubrir y Validar Scripts Canónicos (83 activos)**:
   - `execute_blender_generator(action="list", category="pbr_textures_and_benches")`
   - `execute_blender_generator(action="dry_run", script_name="generar_material_test_bench_v5.py")`
2. **Síntesis de Texturas PBR 2K e Inspección Visual**:
   - `execute_blender_generator(action="run", script_name="modular_procesar_mapas_pbr_cinematograficos.py", output_dir="outputs/blender_lab")`
   - `execute_blender_generator(action="run", script_name="generar_material_test_bench_v5.py", output_dir="outputs/blender_lab")` y revisar el render con `read_file`.
3. **Geometría Modular y Exportación FBX**:
   - `execute_blender_generator(action="run", script_name="generar_catalogo_modular_90_master_oficial.py")`
   - `execute_blender_generator(action="run", script_name="exportar_90_activos_modulares_fbx.py")`
4. **Montaje y Render en Unreal Engine 5**:
   - Invocar `build_scene(scene_config=..., engine="ue5")` y `render_video(scene_path=..., output_path=..., engine="ue5")` desde `ianimation-3d`.

---

## Receta 6: Mundos Procedurales `.r16`/WFC Offline + Activos Hunyuan3D/Rodin/PolyHaven (`AOE + UAF`)

**Objetivo**: Generar terrenos UE5 `.r16` con erosión hidráulica/térmica y niveles WFC sin abrir Blender, o sintetizar/importar activos 3D neurales y librerías CC0 directamente en una sesión viva de Blender.

**Subsistema**: `aoe-blender-mcp` ([`packages/asset-orchestration-engine/`](../packages/asset-orchestration-engine/))

1. **Generación de Mundos Offline (sin Blender GUI)**:
   - **Terreno Macro (`UAF-81.91`)**: `aoe_generate_terrain(name="Sector7_Basin", width=128, height=128, seed=42, hydraulic_droplets=3500, thermal_iterations=6)` $\to$ exporta `.r16` 16-bit + 5 weightmaps `.r8` + manifiesto UE5.
   - **Nivel Procedural (`UAF-81.90`)**: `aoe_generate_wfc_level(width=7, height=7, seed=42, tile_size_meters=4.0)` $\to$ exporta manifiesto JSON UE5 con fronteras selladas.
   - **Catálogo de Módulos AOE/UAF**: `aoe_inspect_modules(category="all")`.
2. **Puente Live con Blender (`localhost:9876`)**:
   - Comprobar conexión: `blender_live(action="bridge_health")`.
   - Generación neural atómica en un paso: `blender_ai_3d_gen(provider="hunyuan3d"|"rodin", action="generate_and_import", text_prompt="...", name="HeroProp")`.
   - Descarga CC0 / modelos 3D: `blender_asset_library(source="polyhaven"|"sketchfab", action="search"|"download", ...)`.
   - Inspección y scripting `bpy`: `blender_live(action="scene_info"|"object_info"|"execute_code"|"viewport_screenshot"|"set_texture", ...)`.
