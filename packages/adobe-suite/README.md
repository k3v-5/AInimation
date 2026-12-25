# `@ianimation/adobe-suite` (`adobe-animation-mcp` v5.0.0)

Servidor MCP consolidado (**8 herramientas MCP, 100% Zero-Any, cero `--legacy-tools`**) especializado en **animación 2D de personajes, rigging `.psd` para Adobe Character Animator, vectores para Adobe Illustrator, voz neural HD con cálculo de visemas/lip-sync y escenografía 2.5D en After Effects**.

> Migrado de `E:\Disco F\Dev\AdobeEngineSuit` aplicando filtro binario estricto contra corrupción heredada en disco (cero archivos en blanco/nulos) y consolidado en v5.0.0 eliminando los duplicados heredados `blender_*` (delegados a `ianimation-3d` y `aoe-blender-mcp`). Ver [`../INGESTION_MANIFEST.json`](../INGESTION_MANIFEST.json).

---

## 8 Herramientas MCP Consolidadas (`src/tools/consolidatedTools.ts`)

- **Punto de entrada activo**: [`src/index.ts`](src/index.ts) (JSON-RPC 2.0 sobre `stdio`, v5.0.0)

| # | Herramienta MCP | Discriminador (`enum`) | Capacidades Cubiertas |
| :---: | :--- | :--- | :--- |
| 1 | `adobe_puppet_build` | `mode`: `standard` \| `multi_angle` \| `walk` \| `from_artwork` \| `add_triggers_physics` | Rigging headless `.psd` con `+Head`, 14 visemas, Head Turner 3/5 ángulos, Walk rig, rebanado desde arte 2D, disparadores emocionales y física `Dangle`/`Draggable`/`Fixed`. |
| 2 | `adobe_puppet_doctor` | `action`: `audit` \| `validate` \| `repair` | Auditoría profunda 0–100, validación contra reglas de Character Animator y auto-reparación de etiquetas de independencia y física. |
| 3 | `adobe_puppet_session` | `action`: `prepare_take` \| `launch` | Empaquetado completo de toma de grabación (WAV 48kHz, visemas JSON, trigger sheet, AE JSX) o lanzamiento de Character Animator. |
| 4 | `adobe_illustrator` | `action`: `create_document` \| `trace_sketch` \| `auto_rig_slice` \| `apply_palette` \| `export_package` \| `execute_jsx` | Automatización vectorial en Adobe Illustrator: mesas de trabajo, Image Trace, rebanado espacial de capas, paletas y exportación `.ai`/`.svg`. |
| 5 | `adobe_voice_lipsync` | `action`: `synthesize_speech` \| `calculate_visemes` \| `export_markers` \| `list_voices` | Síntesis de voz WAV 48kHz 16-bit PCM (estándar o neural expresiva), cálculo de fonemas/visemas y marcadores `.jsx`/`.json`/`.csv`. |
| 6 | `adobe_25d_stage` | `action`: `generate_manifest` \| `setup_stage` \| `apply_expression` \| `import_puppet` \| `render_comp` \| `batch_render` \| `execute_jsx` | Escenarios 2.5D con cámara parallax en After Effects, expresiones squash/stretch y rebote por audio, e invocación `aerender`. |
| 7 | `adobe_pipeline_produce` | `pipeline`: `talking_character` \| `social_clip` | Pipelines autónomos de un clic: personaje parlante completo (`.psd` + WAV 48kHz + cues) o cápsula social 9:16 / 16:9. |
| 8 | `adobe_diagnostics` | `action`: `environment` \| `roadmap` \| `preview_base64` | Detección de apps Adobe instaladas, estado del roadmap y codificación de frames renderizados en Base64 PNG/JPEG para inspección visual. |

---

## Arquitectura Interna y Utilidades

- **12 Motores Core en TypeScript (`src/core/`) + `edge_synth.py`**:
  `AdobeDetector.ts`, `BlenderEngine.ts`, `CharacterAnimatorDeepEngine.ts`, `NeuralSpeechEngine.ts`, `PhaseTracker.ts`, `PipelineManager.ts`, `PuppetBuilder.ts`, `SceneManifestBuilder.ts`, `VbsRunner.ts`, `VectorCelShadowBoundaryGenerator.ts`, `VisemeDrawer.ts`, `WavGenerator.ts`.
- **Handlers internos respaldados**: [`src/tools/`](src/tools/) (`characterTools.ts`, `illustratorTools.ts`, `audioTools.ts`, `afterEffectsTools.ts`, `pipelineTools.ts`), orquestados exclusivamente a través de [`src/tools/consolidatedTools.ts`](src/tools/consolidatedTools.ts).
- **Utilidades Python/JS y tests**: [`legacy/`](legacy/), [`scripts/`](scripts/), [`tests/`](tests/) (8 suites Vitest + 16 fixtures PNG) y documentación de diseño en [`docs/`](docs/).

---

## Instalación y Uso

```powershell
cd packages\adobe-suite
npm install
npm run build
npm test
```
