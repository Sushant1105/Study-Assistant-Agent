from pypdf import PdfReader
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter

reader=PdfReader("notes.pdf")
text="\n".join(page.extract_text() or "" for page in reader.pages)

splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
chunks = splitter.split_text(text)

model=SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
chunk_vectors=model.encode(chunks,normalize_embeddings=True)

def search(question,k=3):
    q=model.encode(question,normalize_embeddings=True)
    scores=chunk_vectors @q
    best=scores.argsort()[::-1][:k]
    return [(float(scores[i]),chunks[i]) for i in best]

print(chunk_vectors.shape)
for score, chunk in search("How does the agent remember things?"):
    print("\nScore:", round(score, 10))
    print(chunk[:300])