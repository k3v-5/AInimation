# `@ianimation/stick-animator` (`stykanimate-mcp` v2.0.0)

Motor headless **2D de figuras articuladas (*stick figures*) con Cinemática Inversa (IK)** y servidor Model Context Protocol consolidado (**6 herramientas MCP, validación estricta `zod/v4`, cero `--legacy-tools`**) basado en StykAnimate, compatible con formatos `.styk`, `.stkz`, `.stykmov`, Pivot Animator (`.piv`, `.stk`) y exportadores HTML5/MP4.

> Migrado íntegro de `E:\Disco F\Dev\StictAnimator` (**100% de archivos fuente intactos**, 0 corrupción) y consolidado de 26 a **6 herramientas orientadas a recursos** en [`stykanimate-mcp/src/server.js`](stykanimate-mcp/src/server.js).

---

## Estructura del Paquete

- [`stykanimate-mcp/`](stykanimate-mcp/): Servidor MCP en Node.js (`>=20`) + códec Python para `.piv`/`.stk`.
  - Documentación optimizada para LLM: [`stykanimate-mcp/llms.txt`](stykanimate-mcp/llms.txt)
  - Entrypoint MCP: [`stykanimate-mcp/src/index.js`](stykanimate-mcp/src/index.js)
- [`cli/`](cli/): 7 scripts de generación y renderización offline (`create-animation-cli.js`, `export-html.js`, `render_mp4.py`, `run-live-test.js`, etc.).
- [`examples/`](examples/): Proyectos de ejemplo listos para abrir e inspeccionar (`cyber_samurai.styk`, `mono_animado.styk`, `stickman_pose.styk`).

---

## 6 Herramientas MCP Consolidadas

| # | Herramienta MCP | Acciones (`action` enum) | Descripción |
| :---: | :--- | :--- | :--- |
| 1 | `styk_capabilities` | *(sin parámetros)* | Reporta formatos soportados (`.styk`, `.stkz`, `.stykmov`, `.piv`, `.stk`), estado del códec Python y proyectos abiertos. |
| 2 | `styk_project` | `open` \| `close` \| `describe` \| `validate` \| `save` \| `timeline` \| `seek` | Ciclo de vida completo de proyectos StykAnimate/Pivot, inspección estructural, timeline de ticks y playhead. |
| 3 | `styk_figure` | `list` \| `describe` \| `add` \| `duplicate` \| `delete` \| `transform` | Inspección de jerarquías de articulaciones, instanciación, duplicado, borrado y transformaciones (mover/rotar/escalar/voltear/alinear). |
| 4 | `styk_pose` | `evaluate` \| `set` \| `ik_move` \| `ik_config` \| `reset` | Evaluación FK/IK en píxeles de lienzo, edición de ángulos/longitudes/raíz, movimiento de efectores IK y configuración de pines/cadenas. |
| 5 | `styk_layer_style` | `layer_list` \| `layer_edit` \| `style_set` | Gestión de capas con orden Z (visibilidad, bloqueo, reordenamiento) y estilos visuales (color, opacidad, grosor). |
| 6 | `styk_timeline` | `keyframe_edit` \| `keyframe_timing` \| `undo` \| `redo` | Edición de fotogramas clave, tiempos en ticks/FPS/lienzo e historial transaccional undo/redo. |

---

## Ejecución y Tests

```powershell
# Instalar dependencias Node del paquete (requerido la primera vez)
cd packages\stick-animator\stykanimate-mcp
npm install

# Arrancar servidor MCP stdio (o HTTP local en :7331 con --transport http)
node src\index.js
```
