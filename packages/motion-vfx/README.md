# `@ianimation/motion-vfx` (`after-effects-motion-engine` v2.0.0)

Plataforma consolidada (**12 herramientas MCP, 100% Zero-Any, cero `--legacy-tools`**) de **Motion Graphics, VFX, Cinematografía Algorítmica, Tipografía Cinética, Data-Viz y Edición Editorial Automática** para Adobe After Effects vía Model Context Protocol (MCP).

> Migrado de `E:\Disco F\Dev\after-effects-mcp` filtrando archivos vacíos/corruptos en disco y consolidado de 72 tools fragmentadas a **12 herramientas de dominio** en [`src/mcp/registry.ts`](src/mcp/registry.ts) y [`src/mcp/bridge/ae-bridge.ts`](src/mcp/bridge/ae-bridge.ts) (v2.0.0, soporta ejecución directa con `npx tsx src/index.ts` y compilado `node dist/index.js`). Ver [`../INGESTION_MANIFEST.json`](../INGESTION_MANIFEST.json).

---

## 12 Herramientas MCP Consolidadas (`src/mcp/registry.ts`)

| # | Herramienta MCP | Acciones (`action` enum) | Dominio y Capacidades |
| :---: | :--- | :--- | :--- |
| 1 | `ae_project` | `create` \| `open` \| `save` \| `close` \| `status` \| `list_revisions` \| `diff` \| `restore` \| `validate` \| `cancel` | Ciclo de vida persistente, validación en 6 capas y control de revisiones inmutables en IR. |
| 2 | `ae_video_orchestrate` | `create_from_script` \| `apply_caption_style` \| `preview_frame` \| `export_jsx` | Orquestación audiovisual multi-agente desde guion, subtítulos cinéticos virales, preview evaluado y compilación a `.jsx`. |
| 3 | `ae_live_bridge` | `run_script` \| `get_results` \| `create_composition` \| `apply_effect` \| `list_presets` \| `set_audio_levels` | Puente vivo directo con Adobe After Effects y descubrimiento de presets `.ffx`. |
| 4 | `ae_social_clips` | `transcribe_audio` \| `detect_viral_clips` \| `auto_reframe` \| `package_release` | Transcripción fonética local sin costo API, detección de clips virales 30–60s (0–100), auto-reframe 16:9→9:16 y empaquetado High-CTR. |
| 5 | `ae_vlog_pipeline` | `classify_footage` \| `match_broll` \| `jump_cut_plan` \| `produce` \| `get_status` | Pipeline autónomo de vlog de 22 fases multi-idioma (A-Roll/B-Roll, silencios, punch-ins y compilación AE). |
| 6 | `ae_dataviz` | `parse_dataset` \| `compile` \| `to_jsx` | Ingesta CSV/JSON, compilación de visualizaciones de datos animadas y transpilación IR AST → ExtendScript `.jsx`. |
| 7 | `ae_editorial_qa` | `run_qa` \| `compare_revisions` \| `trim_plan` \| `detect_redundancy` | Auditoría Editorial Document v4 (estructura, ritmo, visual, audio), diffs semánticos, recorte inteligente y detección de redundancias. |
| 8 | `ae_compositing` | `detect_subjects` \| `text_behind_subject` \| `multi_take_clones` | Detección de contornos/sujetos, sándwich de profundidad texto-detrás-del-sujeto y clonación multi-toma en una sola placa. |
| 9 | `ae_vfx_optics_temporal` | `snap_zooms` \| `fisheye` \| `dolly_zoom` \| `posterize_time` \| `speed_ramp` \| `temporal_plan` | Óptica de cámara (Crash/Snap Zooms, Fisheye, Vertigo Dolly Zoom) y remapeo temporal (Posterize Time, Speed Ramps $C^1$ al beat). |
| 10 | `ae_vfx_film_rhythm_type` | `film_grain_halation` \| `color_grading` \| `film_plan` \| `flash_cuts` \| `blackout_drop` \| `rhythm_plan` \| `brutalist_title` \| `liquid_chrome` \| `typography_plan` | Emulación fílmica Kodak 16mm/35mm + halación, cortes estroboscópicos/blackout y tipografía cinética brutalista TIME Style / cromo líquido. |
| 11 | `ae_vfx_camera_photonics` | `snorricam` \| `infinite_zoom` \| `spatial_plan` \| `gyro_roll` \| `whip_pan` \| `mechanics_plan` \| `shutter_drag` \| `anamorphic_flare` \| `flir_thermal` \| `photonics_plan` | Cinematografía espacial (Snorricam, portales de zoom infinito), mecánica (giros 360°, whip-pans) y fotónica (echo, flares anamórficos, FLIR térmico). |
| 12 | `ae_vfx_mixed_kinetics` | `manga_impact` \| `speed_lines` \| `sprocket_holes` \| `mixed_media_plan` \| `audio_physics` \| `aspect_breathing` \| `datamosh` \| `stem_kinetics_plan` | Estética anime/celuloide (impact frames, speed lines, perforaciones 35mm) y cinética reactiva al subgrave 808, aspect-ratio breathing y datamosh Y2K. |

---

## CLIs Incluidos (`bin/`)

- `motion-engine` ([`bin/motion-engine.js`](bin/motion-engine.js))
- `auto-clip` ([`bin/auto-clip.js`](bin/auto-clip.js))
- `vlog-cli` ([`bin/vlog-cli.js`](bin/vlog-cli.js))
- `editorial-cli` ([`bin/editorial-cli.js`](bin/editorial-cli.js))

## Documentación Técnica y Reglas

- Guía operativa interna para IA: [`docs/AI_AGENT_MANUAL.md`](docs/AI_AGENT_MANUAL.md)
- Reglas de estilo visual (Editorial Poster / TIME Style): [`docs/USER_DESIGN_PREFERENCES.md`](docs/USER_DESIGN_PREFERENCES.md)
- Reglas de testing e invariantes: [`AGENTS.md`](AGENTS.md) y especificaciones en [`spec/`](spec/).
