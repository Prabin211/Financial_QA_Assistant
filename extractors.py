# extractors.py
import pdfplumber
import pandas as pd
from typing import Tuple, List

def extract_from_pdf(file_obj) -> Tuple[str, List[pd.DataFrame]]:
    tables = []
    text_parts = []
    with pdfplumber.open(file_obj) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            text_parts.append(text)
            page_tables = page.extract_tables()
            for t in page_tables:
                if t:
                    df = pd.DataFrame(t[1:], columns=t[0]) if len(t) > 1 else pd.DataFrame(t)
                    tables.append(df)
    full_text = "\n".join(text_parts)
    return full_text, tables

def extract_from_excel(file_obj) -> Tuple[str, List[pd.DataFrame]]:
    xls = pd.ExcelFile(file_obj)
    tables = []
    text_parts = []
    for sheet in xls.sheet_names:
        df = xls.parse(sheet, header=None)
        df = df.dropna(how='all').dropna(axis=1, how='all')
        if not df.empty:
            tables.append(df)
            text_parts.append(f"Sheet: {sheet}\n{df.head(10).to_csv(index=False)}")
    return "\n".join(text_parts), tables
