import { characterTools } from './characterTools.js';
import { illustratorTools } from './illustratorTools.js';
import { audioTools } from './audioTools.js';
import { afterEffectsTools } from './afterEffectsTools.js';
import { pipelineTools } from './pipelineTools.js';

export interface ToolContentItem {
  type: string;
  text?: string;
  data?: string;
  mimeType?: string;
}

export interface ToolResultPayload {
  content: ToolContentItem[];
  isError?: boolean;
}

export type ToolHandler = (args: Record<string, unknown>) => Promise<ToolResultPayload>;

export interface ConsolidatedToolDefinition {
  name: string;
  description: string;
  inputSchema: {
    type: 'object';
    properties: Record<string, Record<string, unknown>>;
    required?: string[];
  };
  handler: ToolHandler;
}

interface InternalToolRecord {
  name: string;
  handler: ToolHandler;
}

const internalHandlers = new Map<string, ToolHandler>();
for (const group of [characterTools, illustratorTools, audioTools, afterEffectsTools, pipelineTools]) {
  for (const tool of group as unknown as InternalToolRecord[]) {
    internalHandlers.set(tool.name, tool.handler);
  }
}

async function dispatchInternal(
  internalName: string,
  args: Record<string, unknown>
): Promise<ToolResultPayload> {
  const handler = internalHandlers.get(internalName);
  if (!handler) {
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify(
            { status: 'ERROR', error: `Internal Adobe handler '${internalName}' not registered.` },
            null,
            2
          ),
        },
      ],
      isError: true,
    };
  }
  return handler(args);
}

function invalidChoice(toolName: string, field: string, value: unknown, allowed: string[]): ToolResultPayload {
  return {
    content: [
      {
        type: 'text',
        text: JSON.stringify(
          {
            status: 'ERROR',
            tool: toolName,
            error: `Invalid ${field} '${String(value ?? '')}'. Expected one of: ${allowed.join(', ')}.`,
          },
          null,
          2
        ),
      },
    ],
    isError: true,
  };
}

export const consolidatedAdobeTools: ConsolidatedToolDefinition[] = [
  {
    name: 'adobe_puppet_build',
    description:
      'Build or enrich an Adobe Character Animator rigged .psd puppet: standard 14-viseme puppet, ' +
      '3/5-view multi-angle Head Turner, Walk behavior rig, artwork-sliced puppet, or trigger/physics injection.',
    inputSchema: {
      type: 'object',
      properties: {
        mode: {
          type: 'string',
          enum: ['standard', 'multi_angle', 'walk', 'from_artwork', 'add_triggers_physics'],
          description: 'Puppet build or enrichment mode.',
        },
        character_name: { type: 'string', description: 'Character display name (for new puppets).' },
        output_path: { type: 'string', description: 'Destination .psd path.' },
        psd_path: { type: 'string', description: 'Existing .psd path when mode="add_triggers_physics".' },
        image_path: { type: 'string', description: 'Optional 2D artwork image path when mode="from_artwork".' },
        views: { type: 'string', description: 'View preset ("3_views" or "5_views") when mode="multi_angle".' },
        width: { type: 'number', description: 'Canvas width in pixels (default 1024).' },
        height: { type: 'number', description: 'Canvas height in pixels (default 1024).' },
        include_limbs: { type: 'boolean', description: 'Include rigged arms and legs.' },
        include_physics_tags: { type: 'boolean', description: 'Include Dangle/Fixed physics tags.' },
        include_physics: { type: 'boolean', description: 'Enable physics tags on multi-angle puppet.' },
        include_hand_triggers: { type: 'boolean', description: 'Add hand gesture swap triggers.' },
        include_face_parallax: { type: 'boolean', description: 'Enable facial depth parallax layers.' },
        include_emotions: { type: 'boolean', description: 'Add emotional expression swap sets.' },
        include_hand_gestures: { type: 'boolean', description: 'Add gesture swap sets (add_triggers_physics).' },
        include_cycle_layers: { type: 'boolean', description: 'Add animated cycle layers (tears/sparks).' },
        include_breathing: { type: 'boolean', description: 'Add breathing behavior tag.' },
        primary_color_rgb: { type: 'array', description: 'Primary outfit RGB tuple [r, g, b].' },
        skin_color_rgb: { type: 'array', description: 'Skin tone RGB tuple [r, g, b].' },
      },
      required: ['mode'],
    },
    handler: async (args) => {
      const mode = String(args.mode ?? '').toLowerCase();
      const map: Record<string, string> = {
        standard: 'ch_scaffold_puppet',
        multi_angle: 'ch_scaffold_multi_angle_puppet',
        walk: 'ch_scaffold_walk_puppet',
        from_artwork: 'ch_slice_artwork_to_puppet',
        add_triggers_physics: 'ch_add_puppet_triggers_and_physics',
      };
      const target = map[mode];
      if (!target) return invalidChoice('adobe_puppet_build', 'mode', args.mode, Object.keys(map));
      return dispatchInternal(target, args);
    },
  },
  {
    name: 'adobe_puppet_doctor',
    description:
      'Audit (0-100 rigging score), validate compliance, or auto-repair missing independence/physics tags ' +
      'in an Adobe Character Animator .psd or .ai puppet.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['audit', 'validate', 'repair'],
          description: 'Diagnostic or repair operation to execute.',
        },
        file_path: { type: 'string', description: 'Target .psd/.ai puppet path for audit or validate.' },
        input_psd_path: { type: 'string', description: 'Input .psd path for repair (defaults to file_path).' },
        output_psd_path: { type: 'string', description: 'Optional repaired output .psd path.' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      if (action === 'audit') return dispatchInternal('ch_audit_puppet_deep', args);
      if (action === 'validate') return dispatchInternal('ch_validate_puppet', args);
      if (action === 'repair') {
        const repairArgs: Record<string, unknown> = {
          ...args,
          input_psd_path: args.input_psd_path ?? args.file_path,
        };
        return dispatchInternal('ch_auto_repair_puppet', repairArgs);
      }
      return invalidChoice('adobe_puppet_doctor', 'action', args.action, ['audit', 'validate', 'repair']);
    },
  },
  {
    name: 'adobe_puppet_session',
    description:
      'Prepare a complete Character Animator recording take bundle (48kHz WAV, viseme JSON cues, trigger sheet, ' +
      'and AE JSX script) or launch Adobe Character Animator with a target puppet.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['prepare_take', 'launch'],
          description: 'Session action: bundle a recording take or launch Character Animator.',
        },
        character_name: { type: 'string', description: 'Character name for prepare_take.' },
        puppet_psd_path: { type: 'string', description: 'Rigged puppet .psd path for prepare_take.' },
        output_dir: { type: 'string', description: 'Output directory for bundled take deliverables.' },
        speech_text: { type: 'string', description: 'Dialogue script to synthesize if audio_path is omitted.' },
        audio_path: { type: 'string', description: 'Optional pre-recorded WAV audio path.' },
        voice: { type: 'string', description: 'Neural voice alias or ID.' },
        fps: { type: 'number', description: 'Timeline frame rate (default 24).' },
        triggers_timeline: { type: 'array', description: 'Optional list of timed trigger events.' },
        file_to_open: { type: 'string', description: 'Target .psd/.chproj file to open when action="launch".' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      if (action === 'prepare_take') return dispatchInternal('ch_prepare_recording_take', args);
      if (action === 'launch') return dispatchInternal('ch_launch_character_animator', args);
      return invalidChoice('adobe_puppet_session', 'action', args.action, ['prepare_take', 'launch']);
    },
  },
  {
    name: 'adobe_illustrator',
    description:
      'Automate Adobe Illustrator vector character workflows: create artboards, vectorize raster sketches, ' +
      'auto-slice paths into Character Animator groups, harmonize color palettes, export .ai/.svg, or run JSX.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['create_document', 'trace_sketch', 'auto_rig_slice', 'apply_palette', 'export_package', 'execute_jsx'],
          description: 'Illustrator automation operation.',
        },
        document_name: { type: 'string', description: 'New document name (create_document).' },
        width: { type: 'number', description: 'Artboard width in pixels.' },
        height: { type: 'number', description: 'Artboard height in pixels.' },
        image_path: { type: 'string', description: 'Raster sketch image path (trace_sketch).' },
        preset: { type: 'string', description: 'Image Trace preset name.' },
        ignore_white: { type: 'boolean', description: 'Strip white background fills during trace.' },
        character_name: { type: 'string', description: 'Character name (auto_rig_slice, export_package).' },
        target_file: { type: 'string', description: 'Optional target Illustrator file path.' },
        palette: { type: 'string', description: 'Designer palette preset name (apply_palette).' },
        custom_hex_colors: { type: 'array', description: 'Custom hex color swatch list.' },
        output_dir: { type: 'string', description: 'Export destination directory (export_package).' },
        script_content: { type: 'string', description: 'Inline ExtendScript code (execute_jsx).' },
        script_path: { type: 'string', description: 'Path to .jsx file (execute_jsx).' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      const map: Record<string, string> = {
        create_document: 'ai_create_document',
        trace_sketch: 'ai_trace_and_clean_sketch',
        auto_rig_slice: 'ai_auto_rig_slice',
        apply_palette: 'ai_apply_color_palette',
        export_package: 'ai_export_character_package',
        execute_jsx: 'ai_execute_jsx',
      };
      const target = map[action];
      if (!target) return invalidChoice('adobe_illustrator', 'action', args.action, Object.keys(map));
      return dispatchInternal(target, args);
    },
  },
  {
    name: 'adobe_voice_lipsync',
    description:
      'Generate 48kHz PCM WAV dialogue (standard or expressive emotional neural TTS), calculate phoneme/viseme ' +
      'timeline cues, export lip-sync markers (.jsx/.json/.csv), or list regional neural voices.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['synthesize_speech', 'calculate_visemes', 'export_markers', 'list_voices'],
          description: 'Voice synthesis or lip-sync operation.',
        },
        text: { type: 'string', description: 'Spoken dialogue script.' },
        output_path: { type: 'string', description: 'Destination WAV or marker output path.' },
        voice: { type: 'string', description: 'Neural voice name or alias (e.g. "es-MX-DaliaNeural").' },
        voice_name: { type: 'string', description: 'Optional standard SAPI/system voice name.' },
        emotion_preset: { type: 'string', description: 'Emotional prosody preset (cheerful, dramatic, etc.).' },
        rate: { type: 'string', description: 'Speech rate adjustment (e.g. "+10%").' },
        pitch: { type: 'string', description: 'Speech pitch adjustment (e.g. "+5Hz").' },
        volume: { type: 'string', description: 'Speech volume adjustment.' },
        words_per_minute: { type: 'number', description: 'Speaking cadence for viseme estimation.' },
        audio_path: { type: 'string', description: 'Optional audio WAV file for marker alignment.' },
        fps: { type: 'number', description: 'Timeline frame rate for exported markers.' },
        format: { type: 'string', description: 'Marker output format ("jsx", "json", or "csv").' },
        language_filter: { type: 'string', description: 'Language/region code filter for list_voices.' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      if (action === 'synthesize_speech') {
        const useExpressive = Boolean(
          args.emotion_preset || args.voice || args.rate || args.pitch || args.volume
        );
        return dispatchInternal(
          useExpressive ? 'audio_generate_expressive_speech' : 'audio_generate_speech',
          args
        );
      }
      if (action === 'calculate_visemes') return dispatchInternal('audio_calculate_viseme_cues', args);
      if (action === 'export_markers') return dispatchInternal('audio_export_lip_sync_markers', args);
      if (action === 'list_voices') return dispatchInternal('audio_list_available_voices', args);
      return invalidChoice('adobe_voice_lipsync', 'action', args.action, [
        'synthesize_speech',
        'calculate_visemes',
        'export_markers',
        'list_voices',
      ]);
    },
  },
  {
    name: 'adobe_25d_stage',
    description:
      'Stage 2D puppets in After Effects 2.5D parallax compositions: generate scene manifests, assemble 3D camera ' +
      'stages, apply squash/stretch or audio-bounce expressions, import puppets, or run aerender jobs.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: [
            'generate_manifest',
            'setup_stage',
            'apply_expression',
            'import_puppet',
            'render_comp',
            'batch_render',
            'execute_jsx',
          ],
          description: '2.5D puppet staging or rendering operation.',
        },
        scene_name: { type: 'string', description: 'Composition / scene name.' },
        manifest_path: { type: 'string', description: 'Input scene manifest JSON path.' },
        output_manifest_path: { type: 'string', description: 'Output manifest JSON path.' },
        output_script_path: { type: 'string', description: 'Generated ExtendScript output path.' },
        file_path: { type: 'string', description: 'Puppet PSD/AI file path (import_puppet).' },
        character_file: { type: 'string', description: 'Character asset path (setup_stage).' },
        background_file: { type: 'string', description: 'Background layer path (setup_stage).' },
        foreground_file: { type: 'string', description: 'Foreground parallax layer path.' },
        audio_file: { type: 'string', description: 'Dialogue audio file path.' },
        lip_sync_jsx_file: { type: 'string', description: 'Lip-sync ExtendScript markers path.' },
        lip_sync_markers_path: { type: 'string', description: 'Lip-sync markers file path (manifest).' },
        layers: { type: 'array', description: 'Explicit 2.5D layer descriptors.' },
        audio_tracks: { type: 'array', description: 'Audio track descriptors.' },
        expression_type: { type: 'string', description: 'Expression preset (squash_stretch, audio_bounce, blink, etc.).' },
        target_layer_name: { type: 'string', description: 'Target AE layer name for expression.' },
        target_property: { type: 'string', description: 'Target AE property path for expression.' },
        params: { type: 'object', description: 'Expression parameter overrides.' },
        custom_code: { type: 'string', description: 'Custom AE expression code.' },
        project_path: { type: 'string', description: 'After Effects .aep project path for aerender.' },
        comp_name: { type: 'string', description: 'Composition name to render or create.' },
        output_file: { type: 'string', description: 'Rendered media destination path.' },
        jobs: { type: 'array', description: 'Batch render queue job definitions.' },
        reuse_process: { type: 'boolean', description: 'Reuse aerender process across batch jobs.' },
        script_content: { type: 'string', description: 'Inline ExtendScript code (execute_jsx).' },
        script_path: { type: 'string', description: 'Path to ExtendScript .jsx file.' },
        width: { type: 'number', description: 'Composition width in pixels.' },
        height: { type: 'number', description: 'Composition height in pixels.' },
        fps: { type: 'number', description: 'Composition frame rate.' },
        duration_seconds: { type: 'number', description: 'Composition duration in seconds.' },
        enable_camera: { type: 'boolean', description: 'Add 2.5D parallax camera.' },
        enable_depth_of_field: { type: 'boolean', description: 'Enable camera depth of field.' },
        execute_now: { type: 'boolean', description: 'Execute generated JSX immediately in After Effects.' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      const map: Record<string, string> = {
        generate_manifest: 'ae_generate_scene_manifest',
        setup_stage: 'ae_setup_25d_stage',
        apply_expression: 'ae_apply_animation_expressions',
        import_puppet: 'ae_import_puppet_scene',
        render_comp: 'ae_render_comp',
        batch_render: 'ae_batch_render_queue',
        execute_jsx: 'ae_execute_jsx',
      };
      const target = map[action];
      if (!target) return invalidChoice('adobe_25d_stage', 'action', args.action, Object.keys(map));
      return dispatchInternal(target, args);
    },
  },
  {
    name: 'adobe_pipeline_produce',
    description:
      'One-click autonomous 2D production pipelines: generate a complete talking character (rigged PSD + 48kHz ' +
      'speech + lip-sync cues) or assemble a 9:16 / 16:9 social animation clip package.',
    inputSchema: {
      type: 'object',
      properties: {
        pipeline: {
          type: 'string',
          enum: ['talking_character', 'social_clip'],
          description: 'End-to-end 2D pipeline to execute.',
        },
        character_name: { type: 'string', description: 'Character name (talking_character).' },
        dialogue_text: { type: 'string', description: 'Spoken dialogue script (talking_character).' },
        project_name: { type: 'string', description: 'Project name (social_clip).' },
        output_dir: { type: 'string', description: 'Destination directory for generated deliverables.' },
        character_file: { type: 'string', description: 'Rigged puppet file (social_clip).' },
        aspect_ratio: { type: 'string', description: 'Target aspect ratio ("9:16", "16:9", "1:1").' },
        background_file: { type: 'string', description: 'Optional background image/video path.' },
        dialogue_audio_file: { type: 'string', description: 'Dialogue WAV audio file (social_clip).' },
        lip_sync_markers_file: { type: 'string', description: 'Lip-sync markers file (social_clip).' },
        voice: { type: 'string', description: 'Neural voice alias or ID.' },
        emotion_preset: { type: 'string', description: 'Emotional prosody preset.' },
        duration_seconds: { type: 'number', description: 'Clip duration in seconds.' },
        enable_secondary_bounce: { type: 'boolean', description: 'Enable secondary motion bounce expression.' },
        launch_character_animator: { type: 'boolean', description: 'Launch Character Animator after generation.' },
      },
      required: ['pipeline'],
    },
    handler: async (args) => {
      const pipeline = String(args.pipeline ?? '').toLowerCase();
      if (pipeline === 'talking_character') return dispatchInternal('pipeline_create_talking_character', args);
      if (pipeline === 'social_clip') return dispatchInternal('pipeline_render_social_clip', args);
      return invalidChoice('adobe_pipeline_produce', 'pipeline', args.pipeline, ['talking_character', 'social_clip']);
    },
  },
  {
    name: 'adobe_diagnostics',
    description:
      'Inspect installed Adobe suite applications/environment, query Adobe roadmap status, or encode a rendered ' +
      '2D/animation preview frame as Base64 PNG/JPEG for direct multimodal inspection.',
    inputSchema: {
      type: 'object',
      properties: {
        action: {
          type: 'string',
          enum: ['environment', 'roadmap', 'preview_base64'],
          description: 'Diagnostic or visual preview action.',
        },
        file_path: { type: 'string', description: 'Image path to encode as Base64 when action="preview_base64".' },
        blend_file: { type: 'string', description: 'Optional .blend fallback to render preview frame from.' },
        frame_number: { type: 'number', description: 'Frame index when rendering preview from blend_file.' },
      },
      required: ['action'],
    },
    handler: async (args) => {
      const action = String(args.action ?? '').toLowerCase();
      if (action === 'environment') return dispatchInternal('ch_inspect_environment', args);
      if (action === 'roadmap') return dispatchInternal('ch_get_roadmap_status', args);
      if (action === 'preview_base64') return dispatchInternal('render_preview_frame_to_base64', args);
      return invalidChoice('adobe_diagnostics', 'action', args.action, ['environment', 'roadmap', 'preview_base64']);
    },
  },
];
