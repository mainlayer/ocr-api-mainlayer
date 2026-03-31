import os
from fastapi import FastAPI, HTTPException, Header, UploadFile, File
from pydantic import BaseModel
from mainlayer import MainlayerClient
from src.ocr import extract_text
from src.billing import calculate_credits

app = FastAPI(
    title="OCR API",
    description="Per-page billed OCR text extraction powered by Mainlayer",
    version="1.0.0",
)

ml = MainlayerClient(api_key=os.environ["MAINLAYER_API_KEY"])
RESOURCE_ID = os.environ["MAINLAYER_RESOURCE_ID"]

ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg", "image/tiff", "image/webp"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


class OcrResponse(BaseModel):
    text: str
    page_count: int
    word_count: int
    confidence: float
    credits_used: float


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.post("/ocr/extract", response_model=OcrResponse)
async def ocr_extract(
    file: UploadFile = File(..., description="PDF or image file to process"),
    x_mainlayer_token: str = Header(..., description="Mainlayer payment token"),
):
    access = await ml.resources.verify_access(RESOURCE_ID, x_mainlayer_token)
    if not access.authorized:
        raise HTTPException(
            status_code=402,
            detail="Payment required. Get access at mainlayer.fr",
        )

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail=f"Unsupported file type '{file.content_type}'. Accepted: PDF, PNG, JPEG, TIFF, WebP.",
        )

    file_bytes = await file.read()

    if len(file_bytes) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File exceeds 50 MB limit.")

    result = extract_text(file_bytes, filename=file.filename or "")
    credits = calculate_credits(result.page_count)

    return OcrResponse(
        text=result.text,
        page_count=result.page_count,
        word_count=result.word_count,
        confidence=result.confidence,
        credits_used=credits,
    )
