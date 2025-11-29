import os, math, json
from pypdf import PdfReader

from agent import add_documents

# simple chunker
def chunk_text(text, chunk_size=800, overlap=100):
    if not text:
        return []
    chunks = []
    start = 0
    L = len(text)
    while start < L:
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start = end - overlap
    return chunks

def extract_text_from_pdf(path):
    reader = PdfReader(path)
    texts = []
    for p in reader.pages:
        try:
            texts.append(p.extract_text() or '')
        except Exception:
            pass
    return '\n'.join(texts)

def ingest_folder(folder='./docs'):
    files = [os.path.join(folder,f) for f in os.listdir(folder) if f.lower().endswith(('.pdf','.txt'))]
    all_chunks = []
    metadatas = []
    ids = []
    idx = 0
    for f in files:
        if f.lower().endswith('.pdf'):
            text = extract_text_from_pdf(f)
        else:
            with open(f,'r',encoding='utf8') as fh:
                text = fh.read()
        chunks = chunk_text(text)
        for c in chunks:
            all_chunks.append(c)
            metadatas.append({'source': os.path.basename(f)})
            ids.append(f"{os.path.basename(f)}_{idx}")
            idx += 1
    if all_chunks:
        add_documents(all_chunks, metadatas=metadatas, ids=ids)
        print(f'Ingested {len(all_chunks)} chunks from {len(files)} files.')
    else:
        print('No text found to ingest.')

if __name__ == '__main__':
    ingest_folder()
