import streamlit as st
import pdfplumber
import re
import pandas as pd
import io
from extractors import hdfc, icici, sbi, axis, amex

# Bank-specific extractors
EXTRACTORS = {
    "HDFC": hdfc.extract,
    "ICICI": icici.extract,
    "SBI": sbi.extract,
    "AXIS": axis.extract,
    "AMEX": amex.extract,
}

# Identify bank
def identify_issuer(text):
    t = text.upper()
    if "HDFC" in t: return "HDFC"
    if "ICICI" in t: return "ICICI"
    if "STATE BANK OF INDIA" in t or "SBI CARD" in t: return "SBI"
    if "AXIS" in t: return "AXIS"
    if "AMERICAN EXPRESS" in t or "AMEX" in t: return "AMEX"
    return "UNKNOWN"

# Extract text from PDF
def extract_text(file):
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text += page.extract_text() or ""
    return text

# Fallback generic extraction
def generic_extract(text):
    out = {}
    m = re.search(r"Cardholder\s*Name\s*[:\-]\s*(.+)", text, re.IGNORECASE)
    out["cardholder_name"] = m.group(1).strip() if m else ""
    m = re.search(r"(?:ending|ending in|\\b)(\\d{4})\\b", text, re.IGNORECASE)
    out["last4"] = m.group(1) if m else ""
    m = re.search(r"Statement\s*Period\s*[:\-]\s*([A-Za-z0-9 ,\\-]+)", text, re.IGNORECASE)
    out["statement_period"] = m.group(1).strip() if m else ""
    m = re.search(r"(?:Payment\s*Due\s*Date|Due\s*Date)\s*[:\-]\s*([A-Za-z0-9, ]+)", text, re.IGNORECASE)
    out["due_date"] = m.group(1).strip() if m else ""
    m = re.search(r"(?:Total\s*Amount\s*Due|Amount\s*Due)\s*[:\-]\s*(₹?\s?[\\d,]+\\.\\d{2})", text, re.IGNORECASE)
    out["total_due"] = m.group(1).strip() if m else ""
    return out

# Streamlit UI
st.title("💳 Credit Card Statement Parser")
st.write("Upload one or more credit card statement PDFs to extract key details automatically.")

uploaded_files = st.file_uploader("Upload PDF files", type=["pdf"], accept_multiple_files=True)

results = []

if uploaded_files:
    for file in uploaded_files:
        st.write(f"📄 Processing **{file.name}** ...")
        text = extract_text(file)
        issuer = identify_issuer(text)
        extractor = EXTRACTORS.get(issuer)
        result = {"File": file.name, "Issuer": issuer}
        if extractor:
            try:
                result.update(extractor(text))
            except Exception as e:
                result["Error"] = str(e)
        else:
            result.update(generic_extract(text))
        results.append(result)

    # Show DataFrame
    df = pd.DataFrame(results)
    st.subheader("📊 Extracted Results")
    st.dataframe(df)

    # Download as CSV
    csv_data = df.to_csv(index=False).encode("utf-8")
    st.download_button("📥 Download CSV", data=csv_data, file_name="parsed_results.csv", mime="text/csv")

    st.success("✅ Extraction Complete!")
