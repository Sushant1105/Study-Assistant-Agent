from pypdf import PdfReader

reader=PdfReader("notes.pdf")
text="\n".join(page.extract_text() or "" for page in reader.pages)

def split(text,size=800,overlap=150):
    chunks=[]
    for start in range(0,len(text),size-overlap):
        chunks.append(text[start:start+size])
    return chunks

chunks=split(text)
print("Characters:",len(text))
print("Chunks",len(chunks))
print(chunks[0])
print("---")
print(chunks[1])