import pytest
from httpx import AsyncClient, ASGITransport
from duckduckgo_mcp_server.server import mcp


@pytest.mark.asyncio
async def test_health_check_endpoint():
    """
    The test verifies that the /health endpoint in a live MCP application returns a 200 status code and a valid JSON payload.
    """
    app = mcp.sse_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "healthy",
        "service": "mcp-server"
    }


@pytest.mark.asyncio
async def test_health_check_method_not_allowed():
    """
    The test verifies that the /health endpoint in an MCP application rejects the POST method.
    """
    app = mcp.sse_app()

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        response = await ac.post("/health")

    assert response.status_code == 405  # Method Not Allowed
