#!/usr/bin/env python3
import argparse, os, re, json, csv
import pdfplumber
import pandas as pd
from extractors import hdfc, icici, sbi, axis, amex

EXTRACTORS = {
    "HDFC": hdfc.extract,
    "ICICI": icici.extract,
    "SBI": sbi.extract,
    "AXIS": axis.extract,
    "AMEX": amex.extract,
}

def identify_issuer(text):
    """Very simple issuer identification based on keywords in text."""
    t = text.upper()
    if "HDFC" in t: return "HDFC"
    if "ICICI" in t: return "ICICI"
    if "STATE BANK OF INDIA" in t or "SBI CARD" in t: return "SBI"
    if "AXIS" in t: return "AXIS"
    if "AMERICAN EXPRESS" in t or "AMEX" in t: return "AMEX"
    return None

def extract_text_from_pdf(path):
    text = ""
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            p = page.extract_text()
            if p:
                text += p + "\n"
    return text

def parse_file(path):
    text = extract_text_from_pdf(path)
    issuer = identify_issuer(text) or "UNKNOWN"
    extractor = EXTRACTORS.get(issuer)
    result = {
        "file": os.path.basename(path),
        "issuer": issuer,
    }
    if extractor:
        try:
            result.update(extractor(text))
        except Exception as e:
            result["error"] = f"extractor_failed: {e}"
    else:
        # Generic fallback parsing using common regexes
        result.update(generic_extract(text))
    return result

def generic_extract(text):
    out = {}
    # Cardholder name common pattern
    m = re.search(r"Cardholder\s*Name\s*[:\-]\s*(.+)", text, re.IGNORECASE)
    out["cardholder_name"] = m.group(1).strip() if m else ""
    # Last 4 digits
    m = re.search(r"(\d{4})\b(?!\d)", text)
    out["last4"] = m.group(1) if m else ""
    # Statement period (simple)
    m = re.search(r"Statement\s*Period\s*[:\-]\s*([A-Za-z0-9 ,\-]+)", text, re.IGNORECASE)
    out["statement_period"] = m.group(1).strip() if m else ""
    # Due date
    m = re.search(r"Payment\s*Due\s*Date\s*[:\-]\s*([A-Za-z0-9, ]+)", text, re.IGNORECASE)
    out["due_date"] = m.group(1).strip() if m else ""
    # Total amount due
    m = re.search(r"Total\s*Amount\s*Due\s*[:\-]\s*(₹?\s?[\d,]+\.\d{2})", text, re.IGNORECASE)
    out["total_due"] = m.group(1).strip() if m else ""
    return out

def save_outputs(results, out_dir="output"):
    os.makedirs(out_dir, exist_ok=True)
    # CSV
    keys = sorted({k for r in results for k in r.keys()})
    csv_path = os.path.join(out_dir, "parsed_results.csv")
    with open(csv_path, "w", newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        for r in results:
            w.writerow(r)
    # JSON
    json_path = os.path.join(out_dir, "parsed_results.json")
    with open(json_path, "w", encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print("Saved:", csv_path, json_path)

def main():
    p = argparse.ArgumentParser(description="Credit Card Statement Parser (CLI)")
    p.add_argument("file", nargs="?", help="PDF file to parse")
    p.add_argument("--dir", help="Directory of PDFs to parse")
    args = p.parse_args()
    paths = []
    if args.dir:
        for f in os.listdir(args.dir):
            if f.lower().endswith(".pdf"):
                paths.append(os.path.join(args.dir, f))
    elif args.file:
        paths.append(args.file)
    else:
        p.print_help()
        return
    results = []
    for path in paths:
        print("Parsing", path)
        r = parse_file(path)
        print(" ->", r)
        results.append(r)
    save_outputs(results)

if __name__ == "__main__":
    main()
