import sqlite3
from uuid import uuid4
import streamlit as st

from agent import graph
from rag_tool import load_pdf


def run_sql(query, values=()):
    conn = sqlite3.connect("chats.db")
    conn.execute("CREATE TABLE IF NOT EXISTS chats (id TEXT PRIMARY KEY, title TEXT)")
    rows = conn.execute(query, values).fetchall()
    conn.commit()
    conn.close()
    return rows


st.title("Study Agent")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid4())
    st.session_state.file_id = None

# Sidebar: PDF upload
uploaded = st.sidebar.file_uploader("Upload a PDF", type="pdf")
if uploaded and uploaded.file_id != st.session_state.file_id:
    try:
        load_pdf(uploaded)
        st.session_state.file_id = uploaded.file_id
        st.sidebar.success("PDF loaded")
    except Exception as e:
        st.sidebar.error(f"Could not load: {e}")

# Sidebar: chats
if st.sidebar.button("➕ New chat"):
    st.session_state.thread_id = str(uuid4())
    st.rerun()

for chat_id, title in run_sql("SELECT id, title FROM chats ORDER BY rowid DESC"):
    if st.sidebar.button(title, key=chat_id):
        st.session_state.thread_id = chat_id
        st.rerun()

config = {
    "configurable": {"thread_id": st.session_state.thread_id},
    "recursion_limit": 10,
}

# Show the open chat
for m in graph.get_state(config).values.get("messages", []):
    if m.type == "human":
        st.chat_message("user").write(m.content)
    elif m.type == "ai" and m.content and not m.tool_calls:
        st.chat_message("assistant").write(m.content)

question = st.chat_input("Ask something")

if question:
    st.chat_message("user").write(question)
    run_sql(
        "INSERT OR IGNORE INTO chats VALUES (?, ?)",
        (st.session_state.thread_id, question[:30]),
    )
    try:
        with st.spinner("Thinking..."):
            graph.invoke({"messages": [("user", question)]}, config)
        st.rerun()
    except Exception as e:
        st.error(f"Error: {e}. Click New chat to continue.")