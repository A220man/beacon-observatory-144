import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "beacon-observatory"}

def test_list_models():
    response = client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert isinstance(data["models"], list)
    # If there are models, verify they have the expected structure
    for model in data["models"]:
        assert "id" in model
        assert "format" in model
        assert "size_bytes" in model
        assert model["format"] in [".stl", ".step", ".stp", ".obj", ".gltf", ".glb"]

def test_get_model_not_found():
    response = client.get("/api/models/nonexistent")
    assert response.status_code == 404

def test_get_model_info_includes_last_modified():
    """Verify that model info endpoint returns last_modified timestamp."""
    response = client.get('/api/models/cube/info')
    assert response.status_code == 200
    data = response.json()
    assert 'last_modified' in data, 'Model info missing last_modified'
    assert isinstance(data['last_modified'], float), f'last_modified should be float, got {type(data["last_modified"])}'
    # Verify it's a reasonable Unix timestamp (should be > 0)
    assert data['last_modified'] > 0
def test_get_model_info_includes_content_type():
    """Verify that model info endpoint returns content_type field."""
    response = client.get('/api/models/cube/info')
    assert response.status_code == 200
    data = response.json()
    assert 'content_type' in data, 'Model info missing content_type'
    # Verify it's a valid MIME type
    assert data['content_type'] in ['model/stl', 'application/step', 'model/obj', 'model/gltf', 'model/glb', 'application/octet-stream']
