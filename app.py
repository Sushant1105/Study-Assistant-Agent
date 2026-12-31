from uuid import uuid4
import streamlit as st

from agent import graph
from rag_tool import load_pdf

st.title("Study Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id=str(uuid4())
    st.session_state.history=[]
    st.session_state.file_id=None

uploaded=st.sidebar.file_uploader("Upload a PDF",type="pdf")

if uploaded and uploaded.file_id != st.session_state.file_id:
    try:
        with st.spinner("Reading PDF..."):
            load_pdf(uploaded)
        st.session_state.file_id = uploaded.file_id
        st.sidebar.success("PDF loaded")
    except Exception as e:
        st.sidebar.error(f"Could not load: {e}")

for role, text in st.session_state.history:
    st.chat_message(role).write(text)

question = st.chat_input("Ask something")

if question:
    st.chat_message("user").write(question)
    config = {
        "configurable": {"thread_id": st.session_state.thread_id},
        "recursion_limit": 10,
    }
    try:
        with st.spinner("Thinking..."):
            result = graph.invoke({"messages": [("user", question)]}, config)
        answer = result["messages"][-1].content
    except Exception as e:
        answer = f"Error: {e}"
        st.session_state.thread_id = str(uuid4())

    st.chat_message("assistant").write(answer)
    st.session_state.history.append(("user", question))
    st.session_state.history.append(("assistant", answer))