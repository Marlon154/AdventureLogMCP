# AdventureLog MCP Server

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io) server that gives AI assistants full access to your [AdventureLog](https://adventurelog.app) instance — locations, trips, visits, checklists, activities, and more.

## Features

55 tools covering every part of AdventureLog:

| Area                | Tools                                                    |
|---------------------|----------------------------------------------------------|
| Locations           | list, get, create, update, delete                        |
| Visits              | list, add, update, delete                                |
| Collections / trips | list, get, create, update, delete                        |
| Notes               | list, get, create, update, delete                        |
| Lodging             | list, create, update, delete                             |
| Transportation      | list, create, update, delete                             |
| Checklists          | list, create, update, delete                             |
| Checklist items     | list, create, update, toggle, delete                     |
| Categories          | list, create, delete                                     |
| Activities          | list, create, delete                                     |
| Trails              | list, create, delete                                     |
| World travel        | countries, visited regions, visited cities (mark/unmark) |
| Search              | full-text search across all content                      |
| Stats               | travel statistics                                        |
| Reverse geocode     | coordinates → city/region/country                        |

## Prerequisites

- A running AdventureLog instance (v0.11 or later)
- A personal API key — create one at **Settings → Security** (or `/settings?tab=security`) in AdventureLog. Enter a name, click **Create Key**, and copy the full `al_…` value immediately — it is only shown once.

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
        "ADVENTURELOG_API_KEY": "add_your_key_here"
      }
    }
  }
}
```

Restart Claude Desktop — the AdventureLog tools will appear automatically.

## Docker

### Portainer (recommended for self-hosters)

1. In Portainer, go to **Stacks → Add stack → Repository**
2. Set the repository URL to `https://github.com/Marlon154/AdventureLogMCP`
3. Leave the compose path as `docker-compose.yml`
4. Under **Environment variables**, add:
   - `ADVENTURELOG_API_KEY` → your API key
   - `ADVENTURELOG_URL` → `http://server:8000` (internal) or your public backend URL
5. Deploy — Portainer clones the repo and builds the image automatically.

> The `adventurelog_default` Docker network must exist (it's created by the AdventureLog stack). Find the exact name with `docker network ls` and set it in the stack's compose if needed.

The MCP server will be reachable at `http://<host>:3001/sse`.

### Adding to an existing `docker-compose.yml`

Paste this block alongside your `web`, `server`, and `db` services:

```yaml
  adventurelog-mcp:
    build: https://github.com/Marlon154/AdventureLogMCP.git#main:mcp-server
    restart: unless-stopped
    ports:
      - "3001:3001"
    environment:
      ADVENTURELOG_URL: http://server:8000      # internal Docker hostname
      ADVENTURELOG_API_KEY: ${ADVENTURELOG_API_KEY}
      MCP_TRANSPORT: sse
      MCP_PORT: "3001"
```

Add `ADVENTURELOG_API_KEY=al_your_key_here` to your existing `.env` file, then:

```bash
docker compose up -d adventurelog-mcp
```

### Connect your client

**Open WebUI** — Admin Panel → Settings → Tools → add:
```
http://adventurelog-mcp:3001
```
Open WebUI fetches `/openapi.json` automatically and registers all tools.

**Claude Desktop** — add to `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "adventurelog": {
      "url": "http://localhost:3001/sse"
    }
  }
}
```
Set `MCP_MODE=mcp` in the container environment to switch to SSE transport.

### Modes

| `MCP_MODE` | Transport | URL | Use with |
|---|---|---|---|
| `api` (default) | OpenAPI / REST | `http://host:3001` | Open WebUI, any OpenAPI client |
| `mcp` | SSE | `http://host:3001/sse` | Claude Desktop, MCP clients |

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
