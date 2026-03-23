import io
import os

from PIL import Image
from fastapi.testclient import TestClient

os.environ["ENABLE_MOCK_OCR"] = "true"
os.environ["USE_CELERY"] = "false"

from app.main import app  # noqa: E402


client = TestClient(app)


def test_health() -> None:
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


def test_upload_and_process_sync() -> None:
    img = Image.new("RGB", (640, 480), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    upload_res = client.post(
        "/api/v1/upload",
        files={"file": ("sample.png", buf.getvalue(), "image/png")},
    )
    assert upload_res.status_code == 200
    document_id = upload_res.json()["document_id"]

    process_res = client.post(f"/api/v1/process/{document_id}")
    assert process_res.status_code == 200

    status_res = client.get(f"/api/v1/status/{document_id}")
    assert status_res.status_code == 200
    assert status_res.json()["status"] in {"processing", "completed"}

    result_res = client.get(f"/api/v1/result/{document_id}")
    assert result_res.status_code == 200
