from io import BytesIO

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app


def png_bytes() -> bytes:
    buffer = BytesIO()
    Image.new("RGB", (1, 1), color="green").save(buffer, format="PNG")
    return buffer.getvalue()


def test_image_analysis_is_explicitly_simulated() -> None:
    with TestClient(app) as client:
        response = client.post("/api/analyze-image", files={"image": ("meal.png", png_bytes(), "image/png")})
    assert response.status_code == 200
    assert response.json()["simulated"] is True


def test_image_analysis_rejects_non_image_content() -> None:
    with TestClient(app) as client:
        response = client.post("/api/analyze-image", files={"image": ("meal.png", b"not an image", "image/png")})
    assert response.status_code == 415
