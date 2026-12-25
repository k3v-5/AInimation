# `@ianimation/blender-procedural-lab` — Laboratorio Procedural 3D y PBR en Blender 5.2 LTS

Colección curada de **83 generadores/exportadores canónicos Python headless para Blender 5.2 LTS** (`40` iteraciones obsoletas `v1..v10` y prototipos `test_*.py` archivados en [`archive/`](archive/README.md)), excluyendo archivos `.blend`/`.fbx` binarios para mantener el repositorio liviano y reproducible por código.

> Todos los scripts fueron validados con **0 archivos corruptos** y se ejecutan de forma determinista con `E:\Blender\blender.exe --factory-startup -b -P <ruta_script.py>`.

---

## Clasificación de Módulos Canónicos

| Directorio | Cantidad | Contenido Principal |
| :--- | :---: | :--- |
| [`generators/characters_and_rigs/`](generators/characters_and_rigs/) | **7** | Personajes riggeados 3D finales (`generar_personaje_riggeado_oficial.py`, `v11`), muñecos ragdoll de prueba (`generar_testdummy_fiel_referencia.py`), supervivientes y estilización Blender. |
| [`generators/animations_and_ik/`](generators/animations_and_ik/) | **7** | Locomoción y combate 3D (`generar_animaciones_locomocion_oficial.py`), solvers IK bimanuales finales (`solver_exacto_v2.py`, `solver_pose_agarre_arma_v3.py`), auditoría ósea y verificación de sockets. |
| [`generators/pbr_textures_and_benches/`](generators/pbr_textures_and_benches/) | **13** | Material Test Bench Shader Balls Pro V5, Trim Sheets 2048x2048, síntesis de mapas PBR (`v2`, BaseColor, Normal DirectX, ORM), shows de texturas oxidadas/lujo Art Déco y texturas HUD. |
| [`generators/modular_kits_and_props/`](generators/modular_kits_and_props/) | **47** | Kits modulares arquitectónicos (Industrial, Art Déco, Plasma, BioLab, Habitat — catálogo maestro de 90 activos), 50 props maestros, bestiario 3D oficial, arsenal de 20 armas y 30 peligros ambientales. |
| [`exporters/`](exporters/) | **9** | Exportadores automatizados a FBX/GLB compatibles con Unreal Engine 5 (`exportar_90_activos_modulares_fbx.py`, `exportar_bestiario_fbx.py`, `exportar_20_armas_fbx.py`, etc.). |
| [`archive/`](archive/README.md) | **40** *(archivados)* | Iteraciones históricas `v1..v10` y scripts de prueba antiguos excluidos del catálogo activo. |
| [`docs/`](docs/) | **10** | Especificaciones arquitectónicas completas (`pipeline_arte.md`, `animacion_locomocion.md`, `catalogo_texturas_modulares.md`, etc.). |

---

## Runner Estandarizado CLI & Invocación MCP (`run_generator.py`)

El paquete incluye un runner seguro con confinamiento de rutas ([`run_generator.py`](run_generator.py)) conectado directamente a la herramienta MCP `execute_blender_generator(action="list"|"dry_run"|"run", ...)` en `ianimation-3d`:

```powershell
# Listar los 83 scripts canónicos agrupados por categoría
C:\Python314\python.exe packages\blender-procedural-lab\run_generator.py --list

# Validar sintaxis y comando sin abrir Blender (dry-run)
C:\Python314\python.exe packages\blender-procedural-lab\run_generator.py --script generar_material_test_bench_v5.py --dry-run

# Ejecutar en modo headless con variables portables IANIMATION_OUT_DIR
C:\Python314\python.exe packages\blender-procedural-lab\run_generator.py --script generar_material_test_bench_v5.py --output-dir outputs\blender_lab
```

> **Nota para Agentes de IA sobre Rutas de Salida**: Varios scripts heredados de `Game/Art` aún contienen rutas históricas de `Game` en sus bloques `__main__`. El runner inyecta `IANIMATION_MONOREPO_ROOT` e `IANIMATION_OUT_DIR` y siempre invoca Blender con `--factory-startup -b -P`.
