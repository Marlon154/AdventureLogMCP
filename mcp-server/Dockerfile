FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY adventurelog_mcp/ ./adventurelog_mcp/

RUN pip install --no-cache-dir .

# MODE: "mcp" (SSE transport) or "api" (OpenAPI/REST for Open WebUI)
ENV MCP_MODE=api
ENV MCP_PORT=3001
# Set at runtime:
# ENV ADVENTURELOG_URL=http://server:8000
# ENV ADVENTURELOG_API_KEY=add_your_key_here

EXPOSE 3001

CMD ["sh", "-c", "if [ \"$MCP_MODE\" = 'api' ]; then adventurelog-api; else adventurelog-mcp; fi"]
