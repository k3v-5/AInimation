import { Server } from '@modelcontextprotocol/sdk/server/index.js';
import { StdioServerTransport } from '@modelcontextprotocol/sdk/server/stdio.js';
import { CallToolRequestSchema, ListToolsRequestSchema } from '@modelcontextprotocol/sdk/types.js';

import { consolidatedAdobeTools, ToolHandler } from './tools/consolidatedTools.js';

const toolMap = new Map<string, ToolHandler>();
for (const tool of consolidatedAdobeTools) {
  toolMap.set(tool.name, tool.handler);
}

const server = new Server(
  {
    name: 'adobe-animation-mcp',
    version: '5.0.0',
  },
  {
    capabilities: {
      tools: {},
    },
  }
);

server.setRequestHandler(ListToolsRequestSchema, async () => {
  return {
    tools: consolidatedAdobeTools.map((t) => ({
      name: t.name,
      description: t.description,
      inputSchema: t.inputSchema,
    })),
  };
});

server.setRequestHandler(CallToolRequestSchema, async (request) => {
  const { name, arguments: args } = request.params;
  const handler = toolMap.get(name);

  if (!handler) {
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify(
            {
              status: 'ERROR',
              error: `Tool '${name}' not found. Available consolidated tools: ${consolidatedAdobeTools.map((t) => t.name).join(', ')}`,
            },
            null,
            2
          ),
        },
      ],
      isError: true,
    };
  }

  try {
    return await handler((args ?? {}) as Record<string, unknown>);
  } catch (err: unknown) {
    const errMsg = err instanceof Error ? err.message : String(err);
    console.error(`[MCP Error in ${name}]:`, err);
    return {
      content: [
        {
          type: 'text',
          text: JSON.stringify({ status: 'ERROR', tool: name, error: errMsg }, null, 2),
        },
      ],
      isError: true,
    };
  }
});

async function main(): Promise<void> {
  const transport = new StdioServerTransport();
  await server.connect(transport);
  console.error(
    `[adobe-animation-mcp] Server running on stdio with ${consolidatedAdobeTools.length} consolidated tools active.`
  );
}

function handleShutdown(signal: string): void {
  console.error(`[adobe-animation-mcp] Received ${signal}. Shutting down cleanly...`);
  process.exit(0);
}

process.on('SIGINT', () => handleShutdown('SIGINT'));
process.on('SIGTERM', () => handleShutdown('SIGTERM'));
process.stdin.on('end', () => handleShutdown('STDIN_END'));
process.stdin.on('close', () => handleShutdown('STDIN_CLOSE'));

main().catch((err: unknown) => {
  console.error('[adobe-animation-mcp] Fatal error:', err);
  process.exit(1);
});
