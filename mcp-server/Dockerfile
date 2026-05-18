FROM python:3.12-slim

WORKDIR /app

COPY pyproject.toml ./
COPY adventurelog_mcp/ ./adventurelog_mcp/

RUN pip install --no-cache-dir .

# Transport: "sse" or "streamable-http" for HTTP mode, "stdio" for local subprocess
ENV MCP_TRANSPORT=sse
ENV MCP_PORT=3001
# Set at runtime:
# ENV ADVENTURELOG_URL=http://server:8000
# ENV ADVENTURELOG_API_KEY=add_your_key_here

EXPOSE 3001

CMD ["adventurelog-mcp"]
