import os
import requests
import streamlit as st

st.title("📄 Mini PDF RAG Assistant")

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000/ask")

question = st.text_input("Ask your question from the PDF:")

if st.button("Ask") and question.strip():
    with st.spinner("Searching for the answer..."):
        try:
            res = requests.post(BACKEND_URL, json={"question": question}, timeout=120)
            if res.status_code == 200:
                st.success(res.json()["result"])
            else:
                st.error(f"Error {res.status_code}: {res.text}")
        except Exception as e:
            st.error(f"Could not connect to the backend: {e}")
            