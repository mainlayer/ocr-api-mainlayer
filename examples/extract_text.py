"""
Example: extract text from a file using the OCR API.

Usage:
    MAINLAYER_TOKEN=<token> python examples/extract_text.py path/to/document.pdf
"""

import os
import sys

import httpx

API_BASE = os.getenv("API_BASE", "http://localhost:8000")
TOKEN = os.getenv("MAINLAYER_TOKEN")

if not TOKEN:
    print("Error: set MAINLAYER_TOKEN environment variable")
    sys.exit(1)


def main() -> None:
    file_path = sys.argv[1] if len(sys.argv) > 1 else None
    if not file_path:
        # Use a tiny in-memory PDF placeholder for demo purposes
        file_content = b"%PDF-1.4 demo content"
        filename = "demo.pdf"
        content_type = "application/pdf"
    else:
        with open(file_path, "rb") as f:
            file_content = f.read()
        filename = os.path.basename(file_path)
        content_type = "application/pdf" if file_path.endswith(".pdf") else "image/png"

    response = httpx.post(
        f"{API_BASE}/ocr/extract",
        files={"file": (filename, file_content, content_type)},
        headers={"x-mainlayer-token": TOKEN},
        timeout=120,
    )

    if response.status_code == 402:
        print("Payment required — get access at https://mainlayer.fr")
        sys.exit(1)

    response.raise_for_status()
    data = response.json()

    print(f"Pages processed : {data['page_count']}")
    print(f"Words detected  : {data['word_count']}")
    print(f"Confidence      : {data['confidence']:.2%}")
    print(f"Credits used    : {data['credits_used']}")
    print("\n--- Extracted Text ---")
    print(data["text"])


if __name__ == "__main__":
    main()
