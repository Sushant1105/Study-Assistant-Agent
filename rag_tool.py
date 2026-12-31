from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.tools import tool

model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)

chunks, pages, vectors = [], [], None

def load_pdf(path):
    global chunks, pages, vectors
    new_chunks, new_pages = [], []
    for number, page in enumerate(PdfReader(path).pages, start=1):
        for piece in splitter.split_text(page.extract_text() or ""):
            new_chunks.append(piece)
            new_pages.append(number)
    if not new_chunks:
        raise ValueError("No text found. The PDF may be scanned.")
    chunks, pages = new_chunks, new_pages
    vectors = model.encode(chunks, normalize_embeddings=True)

@tool
def search_notes(query: str) -> str:
    """Search the user's loaded PDF (their notes or document). Results include page numbers."""
    q = model.encode(query, normalize_embeddings=True)
    best = (vectors @ q).argsort()[::-1][:3]
    return "\n\n---\n\n".join(f"[Page {pages[i]}]\n{chunks[i]}" for i in best)

load_pdf("notes.pdf") 