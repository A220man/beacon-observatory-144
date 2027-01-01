import pytest
import httpx
from backend.main import app


transport = httpx.ASGITransport(app=app)


@pytest.fixture
def client():
    return httpx.AsyncClient(transport=transport, base_url="http://testserver")


async def _run_test():
    async with client() as c:
        yield c


@pytest.mark.asyncio
async def test_health():
    async with transport:
        async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
            response = await c.get("/health")
            assert response.status_code == 200
            assert response.json() == {"status": "ok", "service": "beacon-observatory"}


@pytest.mark.asyncio
async def test_list_models():
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
        response = await c.get("/api/models")
        assert response.status_code == 200
        data = response.json()
        assert "models" in data
        assert isinstance(data["models"], list)
        for model in data["models"]:
            assert "id" in model
            assert "format" in model
            assert "size_bytes" in model
            assert model["format"] in [".stl", ".step", ".stp", ".obj", ".gltf", ".glb"]


@pytest.mark.asyncio
async def test_get_model_not_found():
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
        response = await c.get("/api/models/nonexistent")
        assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_model_info_includes_last_modified():
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
        response = await c.get('/api/models/cube/info')
        assert response.status_code == 200
        data = response.json()
        assert 'last_modified' in data, 'Model info missing last_modified'
        assert isinstance(data['last_modified'], float), f'last_modified should be float, got {type(data["last_modified"])}'
        assert data['last_modified'] > 0


@pytest.mark.asyncio
async def test_get_model_info_includes_content_type():
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
        response = await c.get('/api/models/cube/info')
        assert response.status_code == 200
        data = response.json()
        assert 'content_type' in data, 'Model info missing content_type'
        assert data['content_type'] in ['model/stl', 'application/step', 'model/obj', 'model/gltf', 'model/glb', 'application/octet-stream']
