# AdventureLog MCP Server

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that gives AI assistants full access to your [AdventureLog](https://adventurelog.app) instance — locations, trips, visits, checklists, activities, and more.

## Features

55 tools covering every part of AdventureLog:

| Area | Tools |
|---|---|
| Locations | list, get, create, update, delete |
| Visits | list, add, update, delete |
| Collections / trips | list, get, create, update, delete |
| Notes | list, get, create, update, delete |
| Lodging | list, create, update, delete |
| Transportation | list, create, update, delete |
| Checklists | list, create, update, delete |
| Checklist items | list, create, update, toggle, delete |
| Categories | list, create, delete |
| Activities | list, create, delete |
| Trails | list, create, delete |
| World travel | countries, visited regions, visited cities (mark/unmark) |
| Search | full-text search across all content |
| Stats | travel statistics |
| Reverse geocode | coordinates → city/region/country |

## Prerequisites

- A running AdventureLog instance (v0.11 or later)
- An API key — create one at **Settings → Security** in AdventureLog

## Quick start — Claude Desktop (stdio)

Install the package:

```bash
cd mcp-server
pip install .
```

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or the equivalent on your OS:

```json
{
  "mcpServers": {
    "adventurelog": {
      "command": "adventurelog-mcp",
      "env": {
        "ADVENTURELOG_URL": "https://adventurelog.example.com",
        "ADVENTURELOG_API_KEY": "al_your_key_here"
      }
    }
  }
}
```

Restart Claude Desktop — the AdventureLog tools will appear automatically.

## Docker — adding to an existing AdventureLog stack

This is the recommended approach when AdventureLog is already running via Docker Compose.

### 1. Get your API key

In AdventureLog, go to **Settings → Security**, create a key, and copy it.

### 2. Add the service to your `docker-compose.yml`

Paste this block into your existing AdventureLog `docker-compose.yml` alongside the `web`, `server`, and `db` services:

```yaml
  adventurelog-mcp:
    build:
      context: ./adventurelog-mcp/mcp-server   # path to this repo's mcp-server/ dir
    restart: unless-stopped
    ports:
      - "3001:3001"
    environment:
      ADVENTURELOG_URL: http://server:8000      # internal Docker hostname
      ADVENTURELOG_API_KEY: ${ADVENTURELOG_API_KEY}
      MCP_TRANSPORT: sse
      MCP_PORT: "3001"
```

Add `ADVENTURELOG_API_KEY=al_your_key_here` to your existing `.env` file.

### 3. Start the service

```bash
docker compose up -d adventurelog-mcp
```

The MCP server is now reachable at `http://<host>:3001/sse`.

### 4. Connect your MCP client

**Claude Desktop** — add to config:

```json
{
  "mcpServers": {
    "adventurelog": {
      "url": "http://localhost:3001/sse"
    }
  }
}
```

**Other SSE-capable MCP clients** — point them at `http://<host>:3001/sse`.

---

## Standalone Docker Compose

If you want to run just the MCP server on its own:

```bash
cd mcp-server
cp .env.example .env
# edit .env — set ADVENTURELOG_URL and ADVENTURELOG_API_KEY
docker compose up -d
```

> When `ADVENTURELOG_URL` points to an external host (e.g. `https://adventurelog.example.com`), you do **not** need to attach to the AdventureLog Docker network.

## Configuration

| Variable | Default | Description |
|---|---|---|
| `ADVENTURELOG_URL` | `http://localhost:8000` | Base URL of the AdventureLog backend |
| `ADVENTURELOG_API_KEY` | _(required)_ | API key from Settings → Security |
| `MCP_TRANSPORT` | `stdio` | Transport mode: `stdio`, `sse`, or `streamable-http` |
| `MCP_PORT` | `3001` | Port for HTTP transports |

## Development

```bash
cd mcp-server
pip install -e .

# Run locally in stdio mode (default)
ADVENTURELOG_URL=http://localhost:8016 \
ADVENTURELOG_API_KEY=al_your_key \
adventurelog-mcp

# Run as SSE server
MCP_TRANSPORT=sse MCP_PORT=3001 \
ADVENTURELOG_URL=http://localhost:8016 \
ADVENTURELOG_API_KEY=al_your_key \
adventurelog-mcp
```

Test with the [MCP Inspector](https://github.com/modelcontextprotocol/inspector):

```bash
npx @modelcontextprotocol/inspector adventurelog-mcp
```
