# app.py
import streamlit as st
import pandas as pd
import subprocess
import json
from extractors import extract_from_pdf, extract_from_excel

st.set_page_config(page_title="Financial Document Q&A Assistant", layout="wide")

st.title("📊 Financial Document Q&A Assistant")

uploaded_file = st.file_uploader("Upload a financial document (PDF or Excel)", type=["pdf", "xlsx", "xls"])

if uploaded_file:
    if uploaded_file.type == "application/pdf":
        text, tables = extract_from_pdf(uploaded_file)
    else:
        text, tables = extract_from_excel(uploaded_file)

    st.subheader("📂 Extracted Content Preview")
    st.text_area("Extracted Text", text[:1000] + "...", height=200)

    if tables:
        st.subheader("📑 Extracted Tables")
        for i, df in enumerate(tables):
            st.write(f"Table {i+1}")
            st.dataframe(df.head(10))

    st.subheader("💬 Ask Questions")
    user_question = st.text_input("Enter your question:")

    if user_question:
        # Combine text + first table for context
        context = text
        if tables:
            context += "\n\n" + tables[0].to_csv(index=False)

        prompt = f"""
        You are a financial analyst. Answer the user's question based only on this financial data:

        Document:
        {context[:4000]}  

        Question: {user_question}
        """

        # Call Ollama (gemma:2b)
        result = subprocess.run(
            ["ollama", "run", "gemma:2b"],
            input=prompt.encode("utf-8"),
            capture_output=True
        )

        answer = result.stdout.decode("utf-8")
        st.markdown(f"**Answer:** {answer}")
