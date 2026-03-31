# ocr-api-mainlayer

[![CI](https://github.com/mainlayer/ocr-api-mainlayer/actions/workflows/ci.yml/badge.svg)](https://github.com/mainlayer/ocr-api-mainlayer/actions/workflows/ci.yml)

A FastAPI service for extracting text from documents with **per-page credit billing** via [Mainlayer](https://mainlayer.fr).

## Features

- `POST /ocr/extract` — upload a PDF or image and receive extracted text
- Per-page billing: 1 credit per page processed
- Supports PDF, PNG, JPEG, TIFF, and WebP
- Confidence score returned with every extraction

## Quickstart

```bash
pip install mainlayer
```

```bash
export MAINLAYER_API_KEY=your_api_key
export MAINLAYER_RESOURCE_ID=your_resource_id
uvicorn src.main:app --reload
```

### Extract text from a file

```python
import httpx

with open("invoice.pdf", "rb") as f:
    resp = httpx.post(
        "http://localhost:8000/ocr/extract",
        files={"file": ("invoice.pdf", f, "application/pdf")},
        headers={"x-mainlayer-token": "<your-token>"},
    )

data = resp.json()
print(data["text"])
print(f"Pages: {data['page_count']}, Credits used: {data['credits_used']}")
```

## API Reference

### `POST /ocr/extract`

**Headers:** `x-mainlayer-token` (required)

**Body:** multipart form — `file` field with the document

**Response:**
```json
{
  "text": "Invoice #INV-2024-0042\nDate: 2024-06-15\n...",
  "page_count": 2,
  "word_count": 142,
  "confidence": 0.97,
  "credits_used": 2.0
}
```

## Payment

Access is gated through Mainlayer payment tokens. Get your token at [mainlayer.fr](https://mainlayer.fr).

## Development

```bash
pip install -e ".[dev]"
pytest tests/
```
