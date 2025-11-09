
# Credit Card Statement Parser (CLI)
A ready-to-run Python CLI project that parses credit card statement PDFs and extracts 5 key data points
from 5 sample issuers (HDFC, ICICI, SBI, Axis, Amex).

## What is included
- `parser.py` : Main CLI script. Run with `python parser.py data/<file.pdf>` or run `python parser.py --dir data/` to parse all.
- `extractors/` : Per-bank extractor templates (hdfc.py, icici.py, sbi.py, axis.py, amex.py)
- `data/` : Sample one-page PDF statements (text-based for demo)
- `output/` : Parsed outputs (.csv and .json when run)
- `requirements.txt` : Suggested Python packages
- `sample_run.sh` : Example commands to run

## How to run (local machine)
1. Create a virtual environment (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate   # or venv\Scripts\activate on Windows
   pip install -r requirements.txt
   ```
2. Run parser on a single file:
   ```bash
   python parser.py data/HDFC_sample.pdf
   ```
   Or parse whole folder:
   ```bash
   python parser.py --dir data/
   ```

## Notes
- This demo uses simple regex-based extractors and text-based sample PDFs. Real-world statements require more robust rules and OCR for scanned PDFs.
- If your PDFs are scanned images, enable OCR (e.g., pytesseract) and convert pages to images before extraction.
