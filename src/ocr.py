"""
Mock OCR engine.

Replace `extract_text` with a real OCR backend (e.g. Tesseract, Google
Vision, AWS Textract) for production use.
"""

from dataclasses import dataclass, field


SAMPLE_PARAGRAPHS = [
    "Invoice #INV-2024-0042",
    "Date: 2024-06-15",
    "Bill To: Acme Corporation, 123 Main Street, Springfield",
    "Description: API Usage — 10 000 calls @ $0.001 each",
    "Subtotal: $10.00",
    "Tax (8%): $0.80",
    "Total Due: $10.80",
]


@dataclass
class OcrResult:
    text: str
    page_count: int
    word_count: int
    confidence: float
    lines: list[str] = field(default_factory=list)


def extract_text(file_bytes: bytes, filename: str = "") -> OcrResult:
    """
    Extract text from document bytes (mock implementation).

    Args:
        file_bytes: Raw file content.
        filename:   Original filename, used to hint at page count.

    Returns:
        OcrResult with extracted text and metadata.
    """
    # Estimate page count from file size (1 page ≈ 50 KB)
    estimated_pages = max(1, len(file_bytes) // 51_200)

    lines = SAMPLE_PARAGRAPHS * estimated_pages
    text = "\n".join(lines)

    return OcrResult(
        text=text,
        page_count=estimated_pages,
        word_count=len(text.split()),
        confidence=0.97,
        lines=lines,
    )
