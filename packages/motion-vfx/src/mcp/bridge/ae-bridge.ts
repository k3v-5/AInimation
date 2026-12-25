import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import * as fs from "fs";
import * as os from "os";
import * as path from "path";

export type AEBridgeAction =
  | "run_script"
  | "get_results"
  | "create_composition"
  | "apply_effect"
  | "list_presets"
  | "set_audio_levels";

function getAETempDir(): string {
  const homeDir = os.homedir();
  const bridgeDir = path.join(homeDir, "Documents", "ae-mcp-bridge");
  if (!fs.existsSync(bridgeDir)) {
    fs.mkdirSync(bridgeDir, { recursive: true });
  }
  return bridgeDir;
}

function readResultsFromTempFile(): string {
  try {
    const tempFilePath = path.join(getAETempDir(), "ae_mcp_result.json");
    if (fs.existsSync(tempFilePath)) {
      const stats = fs.statSync(tempFilePath);
      const content = fs.readFileSync(tempFilePath, "utf8");
      const thirtySecondsAgo = new Date(Date.now() - 30 * 1000);
      if (stats.mtime < thirtySecondsAgo) {
        return JSON.stringify({
          warning: "Result file appears to be stale (not recently updated).",
          lastModified: stats.mtime.toISOString(),
          originalContent: content,
        });
      }
      return content;
    }
    return JSON.stringify({ error: "No results file found. Please run a script in After Effects first." });
  } catch (error: unknown) {
    return JSON.stringify({ error: `Failed to read results: ${String(error)}` });
  }
}

async function waitForBridgeResult(
  expectedCommand?: string,
  timeoutMs: number = 5000,
  pollMs: number = 250
): Promise<string> {
  const start = Date.now();
  const resultPath = path.join(getAETempDir(), "ae_mcp_result.json");
  let lastSize = -1;

  while (Date.now() - start < timeoutMs) {
    if (fs.existsSync(resultPath)) {
      try {
        const content = fs.readFileSync(resultPath, "utf8");
        if (content && content.length > 0 && content.length !== lastSize) {
          lastSize = content.length;
          try {
            const parsed = JSON.parse(content) as Record<string, unknown>;
            if (!expectedCommand || parsed._commandExecuted === expectedCommand) {
              return content;
            }
          } catch {
            // Wait until valid JSON is fully flushed by After Effects bridge
          }
        }
      } catch {
        // Retry on transient read lock
      }
    }
    await new Promise((r) => setTimeout(r, pollMs));
  }
  return JSON.stringify({
    error: `Timed out waiting for bridge result${expectedCommand ? ` for command '${expectedCommand}'` : ""}.`,
  });
}

function writeCommandFile(command: string, args: Record<string, unknown> = {}): void {
  const commandFile = path.join(getAETempDir(), "ae_command.json");
  const commandData = {
    command,
    args,
    timestamp: new Date().toISOString(),
    status: "pending",
  };
  fs.writeFileSync(commandFile, JSON.stringify(commandData, null, 2));
}

function clearResultsFile(): void {
  const resultFile = path.join(getAETempDir(), "ae_mcp_result.json");
  const resetData = {
    status: "waiting",
    message: "Waiting for new result from After Effects...",
    timestamp: new Date().toISOString(),
  };
  fs.writeFileSync(resultFile, JSON.stringify(resetData, null, 2));
}

function uniqueExistingDirs(pathsToCheck: string[]): string[] {
  const seen = new Set<string>();
  const result: string[] = [];

  for (const p of pathsToCheck) {
    if (!p) continue;
    const normalized = path.normalize(p);
    if (seen.has(normalized)) continue;
    if (fs.existsSync(normalized)) {
      try {
        if (fs.statSync(normalized).isDirectory()) {
          seen.add(normalized);
          result.push(normalized);
        }
      } catch {
        // Skip unreadable paths
      }
    }
  }

  return result;
}

function getDefaultPresetRoots(): string[] {
  const home = os.homedir();
  const appData = process.env.APPDATA || "";
  const programFiles = process.env.ProgramFiles || "C:\\Program Files";

  const roots = [
    path.join(home, "Documents", "Adobe"),
    path.join(home, "Documents", "Adobe", "After Effects"),
    path.join(home, "Documents", "Adobe", "After Effects User Presets"),
    path.join(appData, "Adobe", "After Effects"),
    path.join(programFiles, "Adobe", "Adobe After Effects 2026", "Support Files", "Presets"),
    path.join(programFiles, "Adobe", "Adobe After Effects 2025", "Support Files", "Presets"),
    path.join(programFiles, "Adobe", "Adobe After Effects 2024", "Support Files", "Presets"),
  ];

  return uniqueExistingDirs(roots);
}

interface PresetFileInfo {
  path: string;
  name: string;
  directory: string;
  size: number;
  modifiedAt: string;
}

function collectPresetFiles(
  roots: string[],
  recursive: boolean,
  query?: string,
  maxResults: number = 500,
  maxDepth: number = 10
): PresetFileInfo[] {
  const results: PresetFileInfo[] = [];
  const loweredQuery = query ? query.toLowerCase() : "";

  function walk(currentDir: string, depth: number): void {
    if (results.length >= maxResults || depth > maxDepth) return;
    let entries: fs.Dirent[] = [];
    try {
      entries = fs.readdirSync(currentDir, { withFileTypes: true });
    } catch {
      return;
    }

    for (const entry of entries) {
      if (results.length >= maxResults) return;
      const entryPath = path.join(currentDir, entry.name);
      if (entry.isDirectory()) {
        if (recursive) walk(entryPath, depth + 1);
        continue;
      }
      if (!entry.isFile() || !entry.name.toLowerCase().endsWith(".ffx")) continue;
      if (
        loweredQuery &&
        !entry.name.toLowerCase().includes(loweredQuery) &&
        !entryPath.toLowerCase().includes(loweredQuery)
      ) {
        continue;
      }

      try {
        const stat = fs.statSync(entryPath);
        results.push({
          path: entryPath,
          name: entry.name,
          directory: currentDir,
          size: stat.size,
          modifiedAt: stat.mtime.toISOString(),
        });
      } catch {
        // Skip unreadable preset entry
      }
    }
  }

  for (const root of roots) {
    if (results.length >= maxResults) break;
    walk(root, 0);
  }

  return results;
}

/**
 * Registers declarative MCP resources exposed by the live After Effects bridge.
 */
export function registerAEBridgeResources(server: McpServer): void {
  server.resource("compositions", "aftereffects://compositions", async (uri) => {
    clearResultsFile();
    writeCommandFile("listCompositions", {});
    const result = await waitForBridgeResult("listCompositions", 6000, 250);
    return {
      contents: [{ uri: uri.href, mimeType: "application/json", text: result }],
    };
  });
}

/**
 * Unified dispatcher for the consolidated `ae_live_bridge` MCP tool.
 */
export async function handleAEBridgeAction(
  action: AEBridgeAction,
  payload: Record<string, unknown> = {}
): Promise<Record<string, unknown>> {
  switch (action) {
    case "run_script": {
      const script = typeof payload.script === "string" ? payload.script.trim() : "";
      if (!script) {
        throw new Error("payload.script is required for action='run_script'.");
      }
      const parameters =
        payload.parameters && typeof payload.parameters === "object"
          ? (payload.parameters as Record<string, unknown>)
          : {};
      clearResultsFile();
      writeCommandFile(script, parameters);
      return { status: "queued", command: script, message: `Command '${script}' queued for After Effects.` };
    }

    case "get_results": {
      const raw = readResultsFromTempFile();
      try {
        return JSON.parse(raw) as Record<string, unknown>;
      } catch {
        return { raw };
      }
    }

    case "create_composition": {
      const name = typeof payload.name === "string" ? payload.name.trim() : "";
      if (!name) {
        throw new Error("payload.name is required for action='create_composition'.");
      }
      writeCommandFile("createComposition", payload);
      return { status: "queued", command: "createComposition", name };
    }

    case "apply_effect": {
      writeCommandFile("applyEffect", payload);
      return { status: "queued", command: "applyEffect", layerIndex: payload.layerIndex ?? null };
    }

    case "list_presets": {
      const presetRoots = Array.isArray(payload.presetRoots)
        ? payload.presetRoots.filter((r): r is string => typeof r === "string")
        : [];
      const roots = uniqueExistingDirs(presetRoots.length > 0 ? presetRoots : getDefaultPresetRoots());
      const recursive = typeof payload.recursive === "boolean" ? payload.recursive : true;
      const query = typeof payload.query === "string" ? payload.query : undefined;
      const maxResults = typeof payload.maxResults === "number" ? Math.max(1, Math.floor(payload.maxResults)) : 500;
      const presets = collectPresetFiles(roots, recursive, query, maxResults);
      return { status: "success", count: presets.length, presets };
    }

    case "set_audio_levels": {
      clearResultsFile();
      writeCommandFile("setLayerAudioLevels", payload);
      const raw = await waitForBridgeResult("setLayerAudioLevels", 7000, 250);
      try {
        return JSON.parse(raw) as Record<string, unknown>;
      } catch {
        return { raw };
      }
    }
  }
}
