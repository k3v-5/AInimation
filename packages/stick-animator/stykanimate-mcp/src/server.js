/**
 * Consolidated StykAnimate MCP Server (6 robust resource-oriented tools, zero legacy).
 *
 * Exposes:
 *   1. styk_capabilities — Formats, Python codec status, and open projects
 *   2. styk_project      — open, close, describe, validate, save, timeline, seek
 *   3. styk_figure       — list, describe, add, duplicate, delete, transform
 *   4. styk_pose         — evaluate, set, ik_move, ik_config, reset
 *   5. styk_layer_style  — layer_list, layer_edit, style_set
 *   6. styk_timeline     — keyframe_edit, keyframe_timing, undo, redo
 */
import { McpServer, ResourceTemplate } from '@modelcontextprotocol/server';
import { z } from 'zod/v4';
import { CodecService } from './codec.js';
import { ProjectStore } from './session.js';
import { projectSummary, poseReport } from './summary.js';
import { registerProjectTools } from './tools/project.js';
import { registerFigureTools } from './tools/figure.js';
import { registerPoseTools } from './tools/pose.js';
import { registerTimelineTools } from './tools/timeline.js';
import { registerLayerTools } from './tools/layer.js';
import { registerHistoryTools } from './tools/history.js';
import { guard, ToolError } from './errors.js';

const VERSION = '2.0.0';

const paramsField = z
  .record(z.string(), z.unknown())
  .optional()
  .describe('Action-specific parameters validated strictly against the underlying StykAnimate schema.');

/**
 * Build the consolidated MCP server.
 *
 * @param {object} [options]
 * @param {ProjectStore} [options.store] The session to work on.
 * @param {CodecService|null} [options.codec] The Python codec, for Pivot files.
 */
export function createServer({ store, codec = null, log = () => {} } = {}) {
  if (!store) {
    throw new Error('createServer needs a session. Build one with createSession().');
  }
  const server = new McpServer({ name: 'stykanimate-mcp', version: VERSION });
  const context = { store, codec, log };

  // Collect all internal StykAnimate tool implementations without exposing fragmented legacy tools.
  const internalRegistry = new Map();
  const internalCollector = {
    registerTool(name, config, handler) {
      internalRegistry.set(name, { config, handler });
    },
  };

  registerProjectTools(internalCollector, context);
  registerFigureTools(internalCollector, context);
  registerPoseTools(internalCollector, context);
  registerTimelineTools(internalCollector, context);
  registerLayerTools(internalCollector, context);
  registerHistoryTools(internalCollector, context);

  async function dispatchInternal(internalName, rawParams = {}, extra) {
    const entry = internalRegistry.get(internalName);
    if (!entry) {
      throw new ToolError('INTERNAL_HANDLER_MISSING', `Internal handler '${internalName}' is not registered.`);
    }
    const schema = entry.config?.inputSchema;
    const validated = schema && typeof schema.parse === 'function' ? schema.parse(rawParams ?? {}) : rawParams ?? {};
    return entry.handler(validated, extra);
  }

  function registerGuarded(name, config, handler) {
    return server.registerTool(name, config, (args, extra) => guard(() => handler(args, extra)));
  }

  // 1. styk_capabilities
  registerGuarded(
    'styk_capabilities',
    {
      title: 'Server capabilities & open projects',
      description:
        'Report supported animation formats (.styk, .stkz, .stykmov, .piv, .stk), Python Pivot codec availability, ' +
        'and currently open projects. Call this first to inspect session readiness.',
      inputSchema: z.object({}),
      annotations: { readOnlyHint: true, idempotentHint: true },
    },
    async () => {
      const projects = store.list().map(project => ({
        id: project.id,
        name: project.name,
        path: project.path,
        format: project.kind,
        dirty: project.dirty,
        keyframes: project.editor.report.keyframes.length,
        figureDefinitions: project.editor.report.figure_types.length,
      }));
      return {
        content: [
          {
            type: 'text',
            text:
              `StykAnimate MCP ${VERSION} (6 consolidated tools). Reads .styk, .stkz and .stykmov directly; ` +
              `${codec ? 'reads and writes .piv and .stk through the bundled Python codec' : 'cannot read Pivot files in this build'}. ` +
              `Writes .styk, .stkz, .stykmov${codec ? ', .piv and .stk' : ''}. ` +
              `${projects.length} project(s) open.`,
          },
        ],
        structuredContent: {
          version: VERSION,
          reads: ['styk', 'stkz', 'stykmov', 'json', ...(codec ? ['piv', 'stk'] : [])],
          writes: ['styk', 'stkz', 'stykmov', ...(codec ? ['piv', 'stk'] : [])],
          pivotCodec: Boolean(codec),
          pythonCodecRunning: Boolean(codec?.running),
          openProjects: projects,
        },
      };
    },
  );

  // 2. styk_project
  registerGuarded(
    'styk_project',
    {
      title: 'Manage stick-figure projects',
      description:
        'Manage StykAnimate (.styk/.stkz/.stykmov) and Pivot (.piv/.stk) project lifecycle: open, close, describe, ' +
        'validate, save, list timeline ticks, or seek the playhead.',
      inputSchema: z.object({
        action: z
          .enum(['open', 'close', 'describe', 'validate', 'save', 'timeline', 'seek'])
          .describe('Project lifecycle operation to run.'),
        params: paramsField,
      }),
      annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    },
    async ({ action, params }, extra) => {
      const map = {
        open: 'project_open',
        close: 'project_close',
        describe: 'project_describe',
        validate: 'project_validate',
        save: 'project_save',
        timeline: 'project_timeline',
        seek: 'project_seek',
      };
      return dispatchInternal(map[action], params, extra);
    },
  );

  // 3. styk_figure
  registerGuarded(
    'styk_figure',
    {
      title: 'Manage stick-figure instances',
      description:
        'List, describe joint hierarchies, instantiate, duplicate, delete, or transform (translate/rotate/scale/flip/align) ' +
        'articulated stick-figure instances across keyframes.',
      inputSchema: z.object({
        action: z
          .enum(['list', 'describe', 'add', 'duplicate', 'delete', 'transform'])
          .describe('Figure management operation to run.'),
        params: paramsField,
      }),
      annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    },
    async ({ action, params }, extra) => {
      const map = {
        list: 'figure_list',
        describe: 'figure_describe',
        add: 'figure_add',
        duplicate: 'figure_duplicate',
        delete: 'figure_delete',
        transform: 'figure_transform',
      };
      return dispatchInternal(map[action], params, extra);
    },
  );

  // 4. styk_pose
  registerGuarded(
    'styk_pose',
    {
      title: 'Evaluate and edit poses & IK',
      description:
        'Evaluate solved forward/inverse kinematics joint coordinates, set joint angles/lengths/root poses, move IK ' +
        'end-effectors (hands/feet), configure IK pin/chain constraints, or reset figures to rest pose.',
      inputSchema: z.object({
        action: z
          .enum(['evaluate', 'set', 'ik_move', 'ik_config', 'reset'])
          .describe('Pose or inverse kinematics operation to run.'),
        params: paramsField,
      }),
      annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    },
    async ({ action, params }, extra) => {
      const map = {
        evaluate: 'pose_evaluate',
        set: 'pose_set',
        ik_move: 'pose_ik_set',
        ik_config: 'pose_set_ik',
        reset: 'pose_reset',
      };
      return dispatchInternal(map[action], params, extra);
    },
  );

  // 5. styk_layer_style
  registerGuarded(
    'styk_layer_style',
    {
      title: 'Manage layers and figure styling',
      description:
        'List z-ordered layers, create/rename/reorder/delete layers or move figures across layers, and update figure ' +
        'or segment colors, opacity, and stroke thickness.',
      inputSchema: z.object({
        action: z
          .enum(['layer_list', 'layer_edit', 'style_set'])
          .describe('Layer or visual styling operation to run.'),
        params: paramsField,
      }),
      annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    },
    async ({ action, params }, extra) => {
      return dispatchInternal(action, params, extra);
    },
  );

  // 6. styk_timeline
  registerGuarded(
    'styk_timeline',
    {
      title: 'Edit keyframes, timing, and undo/redo history',
      description:
        'Add/delete/duplicate/reorder animation keyframes, update keyframe tick durations, FPS, or canvas dimensions, ' +
        'and undo or redo non-destructive project edits.',
      inputSchema: z.object({
        action: z
          .enum(['keyframe_edit', 'keyframe_timing', 'undo', 'redo'])
          .describe('Timeline or history operation to run.'),
        params: paramsField,
      }),
      annotations: { readOnlyHint: false, destructiveHint: false, idempotentHint: false },
    },
    async ({ action, params }, extra) => {
      const map = {
        keyframe_edit: 'keyframe_edit',
        keyframe_timing: 'keyframe_timing',
        undo: 'history_undo',
        redo: 'history_redo',
      };
      return dispatchInternal(map[action], params, extra);
    },
  );

  registerResources(server, context);
  return server;
}

/** Create the session the tools work on: open projects and the codec. */
export function createSession({ pivot = true, log = () => {} } = {}) {
  const codec = pivot ? new CodecService({ log }) : null;
  const store = new ProjectStore({ codec });
  return { store, codec };
}

function registerResources(server, { store }) {
  server.registerResource(
    'project-summary',
    'stykanimate://projects',
    {
      title: 'Open projects',
      description: 'A summary of every project this session holds open.',
      mimeType: 'application/json',
    },
    async uri => ({
      contents: [
        {
          uri: uri.href,
          mimeType: 'application/json',
          text: JSON.stringify(store.list().map(projectSummary), null, 2),
        },
      ],
    }),
  );

  server.registerResource(
    'project-document',
    new ResourceTemplate('stykanimate://projects/{project}/document', {
      list: async () => ({
        resources: store.list().map(project => ({
          uri: `stykanimate://projects/${project.id}/document`,
          name: `${project.name} document`,
          title: `${project.name} document`,
          description: 'The editable document of the project.',
          mimeType: 'application/json',
        })),
      }),
    }),
    {
      title: 'Project document',
      description:
        'The whole editable document of a project, in the native StykAnimate schema. ' +
        'Use it to read the project exactly; change it through the tools, not by editing this text.',
      mimeType: 'application/json',
    },
    async (uri, { project } = {}) => {
      const target = store.require(project);
      return {
        contents: [
          {
            uri: uri.href,
            mimeType: 'application/json',
            text: JSON.stringify(target.editor.serialize(), null, 2),
          },
        ],
      };
    },
  );

  server.registerResource(
    'project-pose',
    new ResourceTemplate('stykanimate://projects/{project}/pose', {
      list: async () => ({
        resources: store.list().map(project => ({
          uri: `stykanimate://projects/${project.id}/pose`,
          name: `${project.name} rig`,
          title: `${project.name} rig`,
          description: 'The solved rig of the project at the playhead.',
          mimeType: 'application/json',
        })),
      }),
    }),
    {
      title: 'Solved rig',
      description: 'The solved rig of a project at one tick: joint positions, segment endpoints and IK state.',
      mimeType: 'application/json',
    },
    async (uri, { project, tick } = {}) => {
      const target = store.require(project);
      const report = poseReport(target.editor, {
        keyframe: target.editor.frameIndex,
        tick: tick === undefined ? undefined : Number(tick),
      });
      return {
        contents: [{ uri: uri.href, mimeType: 'application/json', text: JSON.stringify(report, null, 2) }],
      };
    },
  );
}

export { guard };
