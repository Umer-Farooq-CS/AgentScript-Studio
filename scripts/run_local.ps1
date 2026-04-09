param(
  [int]$Port = 3333
)

$env:MCP_REGISTRY_URL = "http://127.0.0.1:$Port"

Write-Host "Starting Local MCP Registry at $env:MCP_REGISTRY_URL"
python -m uvicorn src.mcp.local_registry:app --host 127.0.0.1 --port $Port

