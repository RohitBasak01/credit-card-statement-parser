def extract(text):
    """
    Return a dict with keys:
    - cardholder_name
    - last4
    - statement_period
    - due_date
    - total_due
    """
    import re

    out = {
        "cardholder_name": "",
        "last4": "",
        "statement_period": "",
        "due_date": "",
        "total_due": ""
    }

    # Cardholder name
    m = re.search(r"Cardholder\s*Name\s*[:\-]\s*(.+)", text, re.IGNORECASE)
    if m:
        out["cardholder_name"] = m.group(1).strip()

    # Last 4 digits (Card ending XXXX)
    m = re.search(r"Card\s*ending\s*(\d{4})", text, re.IGNORECASE)
    if not m:
        m = re.search(r"Ending\s*(\d{4})", text, re.IGNORECASE)
    if not m:
        m = re.search(r"(\d{4})\b", text)
    if m:
        out["last4"] = m.group(1).strip()

    # Statement Period
    m = re.search(r"Statement\s*Period\s*[:\-]\s*([A-Za-z0-9 ,\-]+)", text, re.IGNORECASE)
    if m:
        out["statement_period"] = m.group(1).strip()

    # Due Date
    m = re.search(r"Payment\s*Due\s*Date\s*[:\-]\s*([A-Za-z0-9 ,]+)", text, re.IGNORECASE)
    if not m:
        m = re.search(r"Due\s*Date\s*[:\-]\s*([A-Za-z0-9 ,]+)", text, re.IGNORECASE)
    if m:
        out["due_date"] = m.group(1).strip()

    # Total Amount Due
    m = re.search(r"Total\s*Amount\s*Due\s*[:\-]\s*(₹?\s?[\d,]+\.\d{2})", text, re.IGNORECASE)
    if not m:
        m = re.search(r"Amount\s*Due\s*[:\-]\s*(₹?\s?[\d,]+\.\d{2})", text, re.IGNORECASE)
    if m:
        out["total_due"] = m.group(1).strip()

    return out
