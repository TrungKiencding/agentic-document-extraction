# He thong Agentic Document Extraction

Du an nay trien khai mot he thong Document AI theo huong production-ready, tap trung backend FastAPI va pipeline Agentic da buoc de trich xuat du lieu co cau truc tu PDF/anh scan.

## 1) Kien truc tong the

```text
[Frontend HTML/JS]
        |
        v
[FastAPI API Layer] ------------------------------+
  - /upload                                       |
  - /process/{id}                                 |
  - /status/{id}                                  |
  - /result/{id}                                  |
  - /visualize/{id}                               |
        |                                         |
        | trigger                                 |
        v                                         |
[Celery Queue] <--> [Redis]                       |
        |                                         |
        v                                         |
[Agent Manager]                                   |
  1. Ingestion Agent                              |
  2. OCR Agent (Google Vision)                    |
  3. Layout Detection Agent                       |
  4. Semantic Structuring Agent                   |
  5. Validation Agent                             |
  6. Output Generator Agent                       |
        |                                         |
        +--> [SQLite metadata]                    |
        +--> [Local file storage (uploads/images)]
```

### Lua chon kien truc
- **Modular monolith + worker async**: don gian van hanh, de test, de scale theo chieu ngang bang worker.
- **AgentManager**: dieu phoi tung step, cho phep re-run tu 1 step de debug.
- **Moi agent doc lap**: input/output ro rang, co retry logic, co logging.

## 2) Cau truc du an

```text
frontend/
 ├── index.html
 ├── app.js
 └── styles.css
backend/
 ├── app/
 │   ├── main.py
 │   ├── api/routes/documents.py
 │   ├── agents/
 │   ├── services/
 │   ├── models/
 │   ├── schemas/
 │   ├── core/
 │   ├── utils/
 │   └── config/
 ├── worker/
 ├── tests/
 ├── docker/
 └── requirements.txt
docker-compose.yml
.env.example
samples/
```

Frontend hien da tach rieng trong thu muc `frontend/`, duoc serve truc tiep tai route goc `/`.

## 3) Pipeline Agentic chi tiet

1. **Ingestion Agent**
   - Nhan file upload.
   - PDF -> image (300 DPI).
   - Tien xu ly anh (denoise + threshold + sharpen).

2. **OCR Agent (Google Vision)**
   - Goi `document_text_detection`.
   - Tra ve `full_text`, `blocks`, `bbox`, `confidence`.

3. **Layout Detection Agent**
   - Rule-based heuristic classify: `logo`, `header`, `paragraph`, `table`, `signature`.

4. **Semantic Structuring Agent**
   - Chuyen OCR text sang:
     - Markdown co section.
     - JSON fields (`fio`, `date`, `email`, `phone`, `address`).

5. **Validation Agent**
   - Kiem tra date/email/phone.
   - Tinh confidence tong hop.

6. **Output Generator Agent**
   - Tao overlay data cho UI bounding boxes.
   - Dong goi output cuoi.

## 4) Huong dan chay local (khong Docker)

### Yeu cau
- Python 3.11+
- (Neu can PDF) cai `poppler`:
  - macOS: `brew install poppler`
  - Ubuntu: `sudo apt-get install poppler-utils`

### Cai dat

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp ../.env.example .env
```

### Chay API

```bash
uvicorn app.main:app --reload --port 8000
```

- UI: [http://localhost:8000/](http://localhost:8000/)
- OpenAPI docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Chay worker (neu dung Celery)

```bash
celery -A worker.tasks worker --loglevel=info
```

## 5) Huong dan chay Docker Compose

```bash
cp .env.example .env
docker compose up --build
```

- API: [http://localhost:8000](http://localhost:8000)
- Redis: `localhost:6379`

## 6) Cau hinh Google Vision that

1. Tao service account tren GCP va cap quyen Vision API.
2. Dat file key JSON va cau hinh:

```env
ENABLE_MOCK_OCR=false
GOOGLE_APPLICATION_CREDENTIALS=/duong/dan/service-account.json
GOOGLE_CLOUD_PROJECT=<project-id>
```

3. Dam bao Vision API da enable trong project GCP.

## 7) API mau (request/response)

### `POST /api/v1/upload`

```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "file=@samples/sample_document.pdf"
```

Response:

```json
{
  "document_id": "80a9343a-1adf-4a4f-b513-016f51e8a44f",
  "status": "uploaded"
}
```

### `POST /api/v1/process/{document_id}`

```bash
curl -X POST "http://localhost:8000/api/v1/process/80a9343a-1adf-4a4f-b513-016f51e8a44f"
```

Response:

```json
{
  "document_id": "80a9343a-1adf-4a4f-b513-016f51e8a44f",
  "status": "queued",
  "message": "Da dua vao hang doi Celery"
}
```

### `GET /api/v1/status/{document_id}`

```json
{
  "document_id": "80a9343a-1adf-4a4f-b513-016f51e8a44f",
  "status": "processing",
  "current_step": "ocr",
  "error_message": null,
  "updated_at": "2026-03-23T03:27:12.623111"
}
```

### `GET /api/v1/result/{document_id}`

```json
{
  "document_id": "80a9343a-1adf-4a4f-b513-016f51e8a44f",
  "status": "completed",
  "confidence_score": 0.8732,
  "markdown": "# HOP DONG MAU ...",
  "data": {
    "title": "HOP DONG MAU",
    "fields": {
      "fio": "Nguyen Van A",
      "date": "2026-03-23",
      "email": "demo@example.com",
      "phone": null,
      "address": "123 Duong ABC, TP.HCM"
    },
    "validation": {
      "issues": [],
      "is_valid": true
    }
  },
  "layout": {
    "pages": [
      {
        "page": 1,
        "blocks": []
      }
    ]
  }
}
```

## 8) Test co ban

```bash
cd backend
pytest -q
```

