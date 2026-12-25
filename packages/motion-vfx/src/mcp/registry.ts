import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { z } from "zod";
import { ProjectRuntime } from "../runtime/ProjectRuntime.js";
import { handleAEBridgeAction, registerAEBridgeResources } from "./bridge/ae-bridge.js";
import { McpResources } from "./resources/mcp-resources.js";
import { RuntimeMCPResources } from "./resources/runtime-resources.js";
import { handleApplyViralCaptionStyle } from "./tools/apply-viral-caption-style.js";
import { handleAutoReframeVideo } from "./tools/auto-reframe-video.js";
import { handleCancelOperation } from "./tools/cancel-operation.js";
import { handleCloseProject } from "./tools/close-project.js";
import {
  compose_multi_take_clones,
  compose_text_behind_subject,
  detect_subjects_in_clip,
} from "./tools/compositing-tools.js";
import { handleCreateProject } from "./tools/create-project.js";
import { handleCreateVideoFromScript } from "./tools/create-video-from-script.js";
import {
  editorial_compile_data_visualization,
  editorial_dataviz_to_jsx,
  editorial_parse_dataset,
} from "./tools/dataviz-tools.js";
import { handleDetectViralClips } from "./tools/detect-viral-clips.js";
import { handleDiffProjectRevisions } from "./tools/diff-project-revisions.js";
import {
  apply_centrifugal_gyro_roll,
  apply_directional_whip_pan,
  compile_dynamic_mechanics_plan,
} from "./tools/dynamic-mechanics-tools.js";
import { handleExportAfterEffectsJSX } from "./tools/export-after-effects-jsx.js";
import {
  apply_auteur_color_grading,
  apply_film_grain_and_halation,
  compile_film_emulation_plan,
} from "./tools/film-tools.js";
import { handleGetProjectStatus } from "./tools/get-project-status.js";
import { handleGetTimelinePreviewFrame } from "./tools/get-timeline-preview-frame.js";
import {
  apply_brutalist_kinetic_title,
  apply_liquid_chrome_text_effect,
  compile_perspective_anchored_typography,
} from "./tools/kinetic-typography-tools.js";
import { handleListProjectRevisions } from "./tools/list-project-revisions.js";
import {
  apply_film_sprocket_holes,
  apply_manga_impact_frame,
  apply_procedural_speed_lines,
  compile_mixed_media_plan,
} from "./tools/mixed-media-tools.js";
import { handleOpenProject } from "./tools/open-project.js";
import {
  apply_fisheye_optics,
  apply_snap_zooms_to_timeline,
  compile_dolly_zoom,
} from "./tools/optics-tools.js";
import { handlePackageSocialRelease } from "./tools/package-social-release.js";
import {
  editorial_detect_redundancy,
  editorial_generate_trim_plan,
} from "./tools/performance-tools.js";
import {
  apply_anamorphic_streak_flare,
  apply_flir_thermal_vision,
  apply_shutter_drag_echo,
  compile_photonics_plan,
} from "./tools/photonics-tools.js";
import {
  editorial_compare_revisions,
  editorial_run_qa,
} from "./tools/qa-tools.js";
import { handleRestoreProjectRevision } from "./tools/restore-project-revision.js";
import {
  apply_blackout_vacuum_drop,
  apply_machine_gun_flash_cuts,
  compile_syncopated_rhythm_cut,
} from "./tools/rhythm-tools.js";
import { handleSaveProject } from "./tools/save-project.js";
import {
  apply_infinite_zoom_portal,
  apply_snorricam_body_lock,
  compile_spatial_cinematography_plan,
} from "./tools/spatial-cinematography-tools.js";
import {
  apply_audio_reactive_physics,
  apply_datamosh_pframe_glitch,
  apply_dynamic_aspect_ratio_breathing,
  compile_stem_kinetics_plan,
} from "./tools/stem-kinetics-tools.js";
import {
  apply_posterize_time,
  compile_speed_ramp_to_beat,
  compile_temporal_orchestration,
} from "./tools/temporal-tools.js";
import { handleTranscribeLocalAudio } from "./tools/transcribe-local-audio.js";
import { handleValidateProject } from "./tools/validate-project.js";
import {
  handleVlogClassifyFootage,
  handleVlogGenerateJumpCutPlan,
  handleVlogGetStatus,
  handleVlogMatchBRoll,
  handleVlogProduce,
} from "./tools/vlog-tools.js";

type JsonToolResponse = {
  content: Array<{ type: "text"; text: string }>;
  isError?: boolean;
};

const PayloadSchema = z
  .record(z.unknown())
  .optional()
  .describe("Action-specific typed parameters forwarded to the underlying motion engine module.");

function okResponse(data: unknown): JsonToolResponse {
  return {
    content: [{ type: "text", text: JSON.stringify(data, null, 2) }],
  };
}

function errResponse(toolName: string, error: unknown): JsonToolResponse {
  const message = error instanceof Error ? error.message : String(error);
  const extra: Record<string, unknown> = {};
  if (error && typeof error === "object") {
    const rec = error as Record<string, unknown>;
    if (rec.details !== undefined) extra.details = rec.details;
    if (rec.context !== undefined) extra.context = rec.context;
  }
  return {
    content: [{ type: "text", text: JSON.stringify({ status: "error", tool: toolName, error: message, ...extra }, null, 2) }],
    isError: true,
  };
}

function invokeTyped<TArgs>(fn: (arg: TArgs) => unknown, payload: Record<string, unknown>): Promise<unknown> {
  return Promise.resolve(fn(payload as unknown as TArgs));
}

function invokeRuntimeTyped<TArgs>(
  fn: (runtime: ProjectRuntime, arg: TArgs) => unknown,
  runtime: ProjectRuntime,
  payload: Record<string, unknown>
): Promise<unknown> {
  return Promise.resolve(fn(runtime, payload as unknown as TArgs));
}

/**
 * Consolidated MCP Registry for After Effects Motion Graphics & VFX Engine (12 tools, zero legacy).
 */
export class McpRegistry {
  private static defaultRuntime = new ProjectRuntime();

  public static registerAll(server: McpServer, runtime: ProjectRuntime = this.defaultRuntime): void {
    // 1. Project lifecycle & immutable revision control (10 actions -> 1 tool)
    server.tool(
      "ae_project",
      "Manage persistent versioned After Effects IR projects: create, open, save, close, status, list_revisions, diff, restore, validate, or cancel active operations.",
      {
        action: z.enum([
          "create",
          "open",
          "save",
          "close",
          "status",
          "list_revisions",
          "diff",
          "restore",
          "validate",
          "cancel",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            create: () => invokeRuntimeTyped(handleCreateProject, runtime, payload),
            open: () => invokeRuntimeTyped(handleOpenProject, runtime, payload),
            save: () => invokeRuntimeTyped(handleSaveProject, runtime, payload),
            close: () => invokeRuntimeTyped(handleCloseProject, runtime, payload),
            status: () => invokeRuntimeTyped(handleGetProjectStatus, runtime, payload),
            list_revisions: () => invokeRuntimeTyped(handleListProjectRevisions, runtime, payload),
            diff: () => invokeRuntimeTyped(handleDiffProjectRevisions, runtime, payload),
            restore: () => invokeRuntimeTyped(handleRestoreProjectRevision, runtime, payload),
            validate: () => invokeRuntimeTyped(handleValidateProject, runtime, payload),
            cancel: () => invokeRuntimeTyped(handleCancelOperation, runtime, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_project", error);
        }
      }
    );

    // 2. Canonical IR script-to-video, captions, preview & JSX export (4 actions -> 1 tool)
    server.tool(
      "ae_video_orchestrate",
      "Orchestrate end-to-end canonical IR video generation from scripts, apply viral kinetic caption presets, inspect evaluated preview frames, or compile executable After Effects .jsx scripts.",
      {
        action: z.enum(["create_from_script", "apply_caption_style", "preview_frame", "export_jsx"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            create_from_script: () => invokeTyped(handleCreateVideoFromScript, payload),
            apply_caption_style: () => invokeTyped(handleApplyViralCaptionStyle, payload),
            preview_frame: () => invokeTyped(handleGetTimelinePreviewFrame, payload),
            export_jsx: () => invokeTyped(handleExportAfterEffectsJSX, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_video_orchestrate", error);
        }
      }
    );

    // 3. Direct Live Adobe After Effects Bridge & .ffx presets (6 actions -> 1 tool)
    server.tool(
      "ae_live_bridge",
      "Control a live Adobe After Effects session via the bridge panel: run predefined ExtendScript commands, fetch results, create compositions, apply effects, list installed .ffx presets, or set audio levels.",
      {
        action: z.enum([
          "run_script",
          "get_results",
          "create_composition",
          "apply_effect",
          "list_presets",
          "set_audio_levels",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          return okResponse(await handleAEBridgeAction(action, payload));
        } catch (error: unknown) {
          return errResponse("ae_live_bridge", error);
        }
      }
    );

    // 4. Social video clipping, transcription, auto-reframe & release packaging (4 actions -> 1 tool)
    server.tool(
      "ae_social_clips",
      "Transcribe local audio/video phonetically at zero API cost, detect top viral 30-60s clips scored 0-100, compute 16:9-to-9:16 dynamic auto-reframe keyframes, or package high-CTR social releases.",
      {
        action: z.enum(["transcribe_audio", "detect_viral_clips", "auto_reframe", "package_release"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            transcribe_audio: () => invokeTyped(handleTranscribeLocalAudio, payload),
            detect_viral_clips: () => invokeTyped(handleDetectViralClips, payload),
            auto_reframe: () => invokeTyped(handleAutoReframeVideo, payload),
            package_release: () => invokeTyped(handlePackageSocialRelease, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_social_clips", error);
        }
      }
    );

    // 5. 22-phase Multi-lingual Vlog Production Pipeline (5 actions -> 1 tool)
    server.tool(
      "ae_vlog_pipeline",
      "Run the 22-phase vlog editing pipeline: classify A-Roll/B-Roll footage, match B-Roll semantically, generate silence jump-cut plans, produce multi-lingual AE ExtendScript projects, or poll run status.",
      {
        action: z.enum(["classify_footage", "match_broll", "jump_cut_plan", "produce", "get_status"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            classify_footage: () => invokeTyped(handleVlogClassifyFootage, payload),
            match_broll: () => invokeTyped(handleVlogMatchBRoll, payload),
            jump_cut_plan: () => invokeTyped(handleVlogGenerateJumpCutPlan, payload),
            produce: () => invokeTyped(handleVlogProduce, payload),
            get_status: () => invokeTyped(handleVlogGetStatus, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_vlog_pipeline", error);
        }
      }
    );

    // 6. Editorial Data Visualization (3 actions -> 1 tool)
    server.tool(
      "ae_dataviz",
      "Parse raw CSV/JSON datasets into normalized structures, compile animated After Effects DataViz specifications, and transpile DataViz IR AST into executable After Effects ExtendScript (.jsx).",
      {
        action: z.enum(["parse_dataset", "compile", "to_jsx"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            parse_dataset: () => invokeTyped(editorial_parse_dataset, payload),
            compile: () => invokeTyped(editorial_compile_data_visualization, payload),
            to_jsx: () => invokeTyped(editorial_dataviz_to_jsx, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_dataviz", error);
        }
      }
    );

    // 7. Editorial QA v4 & Performance Trimming (4 actions -> 1 tool)
    server.tool(
      "ae_editorial_qa",
      "Audit Editorial Documents against v4 structural/pacing/visual/audio QA rules, compare semantic revisions, compute smart trim & best-take plans, or detect dialogue redundancy.",
      {
        action: z.enum(["run_qa", "compare_revisions", "trim_plan", "detect_redundancy"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            run_qa: () => invokeTyped(editorial_run_qa, payload),
            compare_revisions: () => invokeTyped(editorial_compare_revisions, payload),
            trim_plan: () => invokeTyped(editorial_generate_trim_plan, payload),
            detect_redundancy: () => invokeTyped(editorial_detect_redundancy, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_editorial_qa", error);
        }
      }
    );

    // 8. Vision-Guided Compositing (3 actions -> 1 tool)
    server.tool(
      "ae_compositing",
      "Perform subject silhouette detection, assemble 3-layer editorial text-behind-subject depth sandwiches, or weave multiple subject takes into a seamless single-plate clone shot.",
      {
        action: z.enum(["detect_subjects", "text_behind_subject", "multi_take_clones"]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            detect_subjects: () => invokeTyped(detect_subjects_in_clip, payload),
            text_behind_subject: () => invokeTyped(compose_text_behind_subject, payload),
            multi_take_clones: () => invokeTyped(compose_multi_take_clones, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_compositing", error);
        }
      }
    );

    // 9. Optics & Temporal VFX (6 actions -> 1 tool)
    server.tool(
      "ae_vfx_optics_temporal",
      "Compile optical camera and temporal VFX for After Effects: percussive snap zooms, vintage fisheye distortion, Vertigo dolly zooms, stylized posterize time, beat-synced C^1 speed ramps, or unified temporal plans.",
      {
        action: z.enum([
          "snap_zooms",
          "fisheye",
          "dolly_zoom",
          "posterize_time",
          "speed_ramp",
          "temporal_plan",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            snap_zooms: () => invokeTyped(apply_snap_zooms_to_timeline, payload),
            fisheye: () => invokeTyped(apply_fisheye_optics, payload),
            dolly_zoom: () => invokeTyped(compile_dolly_zoom, payload),
            posterize_time: () => invokeTyped(apply_posterize_time, payload),
            speed_ramp: () => invokeTyped(compile_speed_ramp_to_beat, payload),
            temporal_plan: () => invokeTyped(compile_temporal_orchestration, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_vfx_optics_temporal", error);
        }
      }
    );

    // 10. Film Emulation, Syncopated Rhythm & Brutalist/Chrome Typography (9 actions -> 1 tool)
    server.tool(
      "ae_vfx_film_rhythm_type",
      "Apply Kodak 16mm/35mm film grain/halation and auteur color grading, frame-quantized flash cuts and blackout vacuum drops, or brutalist TIME-style editorial & liquid chrome kinetic typography.",
      {
        action: z.enum([
          "film_grain_halation",
          "color_grading",
          "film_plan",
          "flash_cuts",
          "blackout_drop",
          "rhythm_plan",
          "brutalist_title",
          "liquid_chrome",
          "typography_plan",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            film_grain_halation: () => invokeTyped(apply_film_grain_and_halation, payload),
            color_grading: () => invokeTyped(apply_auteur_color_grading, payload),
            film_plan: () => invokeTyped(compile_film_emulation_plan, payload),
            flash_cuts: () => invokeTyped(apply_machine_gun_flash_cuts, payload),
            blackout_drop: () => invokeTyped(apply_blackout_vacuum_drop, payload),
            rhythm_plan: () => invokeTyped(compile_syncopated_rhythm_cut, payload),
            brutalist_title: () => invokeTyped(apply_brutalist_kinetic_title, payload),
            liquid_chrome: () => invokeTyped(apply_liquid_chrome_text_effect, payload),
            typography_plan: () => invokeTyped(compile_perspective_anchored_typography, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_vfx_film_rhythm_type", error);
        }
      }
    );

    // 11. Spatial Cinematography, Dynamic Mechanics & Optical Photonics (10 actions -> 1 tool)
    server.tool(
      "ae_vfx_camera_photonics",
      "Compile spatial cinematography (Snorricam body lock, infinite zoom portals), dynamic mechanics (360-deg gyro rolls, directional whip-pans), and photonics (shutter drag echo, anamorphic streak flares, FLIR thermal vision).",
      {
        action: z.enum([
          "snorricam",
          "infinite_zoom",
          "spatial_plan",
          "gyro_roll",
          "whip_pan",
          "mechanics_plan",
          "shutter_drag",
          "anamorphic_flare",
          "flir_thermal",
          "photonics_plan",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            snorricam: () => invokeTyped(apply_snorricam_body_lock, payload),
            infinite_zoom: () => invokeTyped(apply_infinite_zoom_portal, payload),
            spatial_plan: () => invokeTyped(compile_spatial_cinematography_plan, payload),
            gyro_roll: () => invokeTyped(apply_centrifugal_gyro_roll, payload),
            whip_pan: () => invokeTyped(apply_directional_whip_pan, payload),
            mechanics_plan: () => invokeTyped(compile_dynamic_mechanics_plan, payload),
            shutter_drag: () => invokeTyped(apply_shutter_drag_echo, payload),
            anamorphic_flare: () => invokeTyped(apply_anamorphic_streak_flare, payload),
            flir_thermal: () => invokeTyped(apply_flir_thermal_vision, payload),
            photonics_plan: () => invokeTyped(compile_photonics_plan, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_vfx_camera_photonics", error);
        }
      }
    );

    // 12. Mixed-Media Anime Kinetics & Audio-Reactive Stem Physics (8 actions -> 1 tool)
    server.tool(
      "ae_vfx_mixed_kinetics",
      "Compile mixed-media anime/celluloid kinetics (manga impact frames, procedural speed lines, 35mm sprocket holes) and stem-reactive physics (808 sub-bass bounce, dynamic aspect-ratio breathing, Y2K datamosh).",
      {
        action: z.enum([
          "manga_impact",
          "speed_lines",
          "sprocket_holes",
          "mixed_media_plan",
          "audio_physics",
          "aspect_breathing",
          "datamosh",
          "stem_kinetics_plan",
        ]),
        payload: PayloadSchema,
      },
      async ({ action, payload = {} }) => {
        try {
          const dispatch: Record<string, () => Promise<unknown>> = {
            manga_impact: () => invokeTyped(apply_manga_impact_frame, payload),
            speed_lines: () => invokeTyped(apply_procedural_speed_lines, payload),
            sprocket_holes: () => invokeTyped(apply_film_sprocket_holes, payload),
            mixed_media_plan: () => invokeTyped(compile_mixed_media_plan, payload),
            audio_physics: () => invokeTyped(apply_audio_reactive_physics, payload),
            aspect_breathing: () => invokeTyped(apply_dynamic_aspect_ratio_breathing, payload),
            datamosh: () => invokeTyped(apply_datamosh_pframe_glitch, payload),
            stem_kinetics_plan: () => invokeTyped(compile_stem_kinetics_plan, payload),
          };
          return okResponse(await dispatch[action]());
        } catch (error: unknown) {
          return errResponse("ae_vfx_mixed_kinetics", error);
        }
      }
    );

    // Declarative MCP Resources
    const resources = McpResources.getStaticResources();
    for (const res of resources) {
      server.resource(res.name, res.uri, async () => {
        return await res.read();
      });
    }

    server.resource("runtime-health", "runtime://health", async () => {
      const text = await RuntimeMCPResources.getResourceContent(runtime, "runtime://health");
      return { contents: [{ uri: "runtime://health", text }] };
    });

    server.resource("runtime-projects", "runtime://projects", async () => {
      const text = await RuntimeMCPResources.getResourceContent(runtime, "runtime://projects");
      return { contents: [{ uri: "runtime://projects", text }] };
    });

    server.resource("runtime-capabilities", "capabilities://runtime", async () => {
      const text = await RuntimeMCPResources.getResourceContent(runtime, "capabilities://runtime");
      return { contents: [{ uri: "capabilities://runtime", text }] };
    });

    registerAEBridgeResources(server);
  }
}
