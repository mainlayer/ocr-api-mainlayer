# OCR API

A FastAPI service for extracting text from documents with **per-page credit billing** via [Mainlayer](https://mainlayer.fr).

This is a production-ready OCR API that automatically bills per page. Supports PDF, PNG, JPEG, TIFF, and WebP files. Deploy instantly and start monetizing document processing.

## Features

- **Multi-format support** — PDF, PNG, JPEG, TIFF, WebP
- **Per-page billing** — 1 credit per page (configurable)
- **Automatic page detection** — correctly counts pages in PDFs and multi-page TIFFs
- **Confidence scores** — receives confidence rating for extracted text
- **Mainlayer integration** — automatic payment verification and billing
- **Production-ready** — handles large files (up to 50 MB), error handling, logging
- **Mock OCR** — realistic test implementation (replace with Tesseract, AWS Textract, Google Vision, etc.)

## 5-Minute Quickstart

### 1. Prerequisites

```bash
git clone <this-repo>
cd ocr-api-mainlayer
python -m venv venv
source venv/bin/activate  # or: .\venv\Scripts\activate on Windows
```

### 2. Install and configure

```bash
pip install -r requirements.txt
cp .env.example .env

# Edit .env with your Mainlayer credentials:
# MAINLAYER_API_KEY=sk_live_...
# MAINLAYER_RESOURCE_ID=res_...
# MAINLAYER_ENABLED=false  # for local testing
```

### 3. Run the server

```bash
# Development with auto-reload
uvicorn src.main:app --reload

# Open http://localhost:8000/docs for interactive API docs
```

### 4. Extract text from a document

```python
import httpx

with open("invoice.pdf", "rb") as f:
    response = httpx.post(
        "http://localhost:8000/ocr/extract",
        files={"file": ("invoice.pdf", f, "application/pdf")},
        headers={"x-mainlayer-token": "token_abc123"},
    )

data = response.json()
print(data["text"])
print(f"Pages: {data['page_count']}")
print(f"Confidence: {data['confidence']:.2%}")
print(f"Cost: ${data['credits_used']} credits")
```

## API Reference

### `POST /ocr/extract`

Extract text from a PDF or image file.

**Request:**
- Multipart form with `file` field (required)

**Headers:**
- `x-mainlayer-token` (required) — Mainlayer payment token

**Supported formats:**
- PDF (`.pdf`)
- Images: PNG (`.png`), JPEG (`.jpg`, `.jpeg`), TIFF (`.tiff`, `.tif`), WebP (`.webp`)

**File size:** Max 50 MB

**Response (200 OK):**
```json
{
  "text": "Invoice #INV-2024-0042\nDate: 2024-06-15\n...",
  "page_count": 2,
  "word_count": 142,
  "confidence": 0.97,
  "credits_used": 2
}
```

**Error (402 Payment Required):**
```json
{
  "error": "payment_required",
  "message": "Get access at mainlayer.fr"
}
```

**Error (415 Unsupported Media Type):**
```json
{
  "error": "unsupported_file_type",
  "detail": "Unsupported file type. Accepted: PDF, PNG, JPEG, TIFF, WebP."
}
```

**Error (413 Payload Too Large):**
```json
{
  "error": "file_too_large",
  "detail": "File exceeds 50 MB limit."
}
```

## Pricing

| Document Type | Cost | Notes |
|---------------|------|-------|
| 1 page (any format) | 1 credit | Flat per-page rate |
| PDF (2-page) | 2 credits | Multi-page PDFs charged per page |
| Image + PDF mix | Variable | Each page counted separately |

**Example costs:**
- 1-page invoice → 1 credit = $0.10
- 10-page contract (PDF) → 10 credits = $1.00
- 50-page report → 50 credits = $5.00

Adjust credit value in Mainlayer dashboard.

## Using a Real OCR Engine

Replace the mock OCR in `src/ocr.py` with a real solution:

### Tesseract (Open Source)

```python
import pytesseract
from pdf2image import convert_from_bytes

def extract_text(file_bytes: bytes, filename: str) -> OcrResult:
    """Replace mock with real Tesseract OCR."""
    if filename.lower().endswith('.pdf'):
        images = convert_from_bytes(file_bytes)
    else:
        images = [Image.open(BytesIO(file_bytes))]

    text_pages = []
    for img in images:
        text = pytesseract.image_to_string(img)
        text_pages.append(text)

    full_text = '\n---\n'.join(text_pages)
    return OcrResult(
        text=full_text,
        page_count=len(images),
        word_count=len(full_text.split()),
        confidence=0.95
    )
```

### AWS Textract

```python
import boto3

textract = boto3.client('textract', region_name='us-east-1')

def extract_text(file_bytes: bytes, filename: str) -> OcrResult:
    """Replace mock with AWS Textract."""
    response = textract.detect_document_text(Document={'Bytes': file_bytes})

    text = '\n'.join([
        block['Text'] for block in response['Blocks']
        if block['BlockType'] == 'LINE'
    ])

    # Count pages (Textract doesn't directly expose this)
    page_count = len(set(
        block.get('Geometry', {}).get('BoundingBox', {})
        for block in response['Blocks']
        if block['BlockType'] == 'PAGE'
    ))

    return OcrResult(
        text=text,
        page_count=page_count or 1,
        word_count=len(text.split()),
        confidence=0.96
    )
```

### Google Cloud Vision

```python
from google.cloud import vision_v1

client = vision_v1.ImageAnnotatorClient()

def extract_text(file_bytes: bytes, filename: str) -> OcrResult:
    """Replace mock with Google Cloud Vision."""
    response = client.document_text_detection(
        image=vision_v1.Image(content=file_bytes)
    )

    text = response.full_text_annotation.text

    return OcrResult(
        text=text,
        page_count=len(response.full_text_annotation.pages),
        word_count=len(text.split()),
        confidence=0.94
    )
```

## Local Development (no payment)

For testing without Mainlayer integration:

```bash
MAINLAYER_ENABLED=false uvicorn src.main:app --reload

# Now requests work without payment tokens
curl -X POST http://localhost:8000/ocr/extract \
  -F "file=@invoice.pdf"
```

## Environment Variables

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MAINLAYER_API_KEY` | Yes* | — | Your Mainlayer API key |
| `MAINLAYER_RESOURCE_ID` | Yes* | — | Mainlayer resource ID for OCR |
| `MAINLAYER_ENABLED` | No | `true` | Set to `false` for local development |
| `MAINLAYER_BASE_URL` | No | `https://api.mainlayer.fr` | Override Mainlayer endpoint |
| `LOG_LEVEL` | No | `INFO` | Logging level (DEBUG, INFO, WARNING, ERROR) |
| `PORT` | No | `8000` | Server port |

*Required only if `MAINLAYER_ENABLED=true`

## Running Tests

```bash
pytest tests/ -v

# With coverage
pytest tests/ --cov=src/
```

## Deployment

### Docker

```bash
docker build -t ocr-api .
docker run -e MAINLAYER_API_KEY=sk_... -e MAINLAYER_RESOURCE_ID=res_... -p 8000:8000 ocr-api
```

### Railway

```bash
railway up
```

### Fly.io

```bash
fly launch
fly deploy
```

## Support

- Docs: [docs.mainlayer.fr](https://docs.mainlayer.fr)
- Issues: GitHub issues on this repository
- Community: [mainlayer.fr/discord](https://mainlayer.fr/discord)
