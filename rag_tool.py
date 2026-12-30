from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.tools import tool

reader=PdfReader("notes.pdf")
text="\n".join(page.extract_text() or "" for page in reader.pages)

splitter=RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=100)
chunks=splitter.split_text(text)

model=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
chunk_vectors=model.encode(chunks,normalize_embeddings=True)

@tool
def search_notes(query: str) -> str:
    """Search the user's study notes about AI agents, tools, LangGraph, memory and RAG."""
    q = model.encode(query, normalize_embeddings=True)
    scores = chunk_vectors @ q
    best = scores.argsort()[::-1][:3]
    return "\n\n---\n\n".join(chunks[i] for i in best)