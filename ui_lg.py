import streamlit as st
import requests, os

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
API_KEY = ("Langgraph Agent")
HEADERS = {"x-api-key": API_KEY}

st.set_page_config(page_title="LangGraph Agent", page_icon="🕸️")
st.title("🕸️ LangGraph Agent")
st.caption("Automatically routes to Document Q&A, Data Analysis, or Web Search.")

if "file_path" not in st.session_state: st.session_state.file_path = ""
if "messages"  not in st.session_state: st.session_state.messages  = []

with st.sidebar:
    st.header("Upload a File")
    st.caption("CSV/XLSX/SQL → Data Analysis · PDF/DOCX/TXT → Document Q&A · No file → Web Search")
    uploaded = st.file_uploader("Any supported file",
                                type=["pdf","docx","txt","md","json","csv","xlsx","xls","sql"])
    if uploaded and st.button("Upload"):
        with st.spinner("Uploading…"):
            try:
                res = requests.post(f"{API_URL}/upload",
                                    files={"file": (uploaded.name, uploaded.getvalue())},
                                    headers=HEADERS)
                if res.status_code == 200:
                    st.session_state.file_path = res.json()["file_path"]
                    st.success("Uploaded!")
                else:
                    st.error(res.text)
            except Exception as e:
                st.error(f"Connection failed: {e}")

    if st.session_state.file_path:
        st.info(f"Active: `{os.path.basename(st.session_state.file_path)}`")
        if st.button("Remove file"):
            st.session_state.file_path = ""

    if st.button("Clear chat"):
        st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("Ask anything…"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                payload = {"question": prompt, "file_path": st.session_state.file_path}
                res = requests.post(f"{API_URL}/chat", json=payload, headers=HEADERS)
                answer = res.json().get("answer", "No answer") if res.ok else f"Error: {res.text}"
            except Exception as e:
                answer = f"Connection failed: {e}"
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})