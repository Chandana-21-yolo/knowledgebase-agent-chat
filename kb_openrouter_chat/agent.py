import os, requests, json
import chromadb
from chromadb.config import Settings

# OpenRouter endpoints
EMBED_URL = "https://openrouter.ai/api/v1/embeddings"
CHAT_URL = "https://openrouter.ai/api/v1/chat/completions"

OPENROUTER_KEY = os.getenv('OPENROUTER_API_KEY')

# Initialize Chroma client with persistence
CHROMA_PERSIST_DIR = os.getenv('CHROMA_PERSIST_DIR', './chromadb_data')
client = chromadb.Client(Settings(chroma_db_impl="duckdb+parquet", persist_directory=CHROMA_PERSIST_DIR))

# Create/get collection
COLLECTION_NAME = 'kb_collection'
try:
    collection = client.get_collection(COLLECTION_NAME)
except Exception:
    collection = client.create_collection(name=COLLECTION_NAME)

def embed_texts(texts, model="openai/text-embedding-3-small"):
    """Call OpenRouter embeddings endpoint for a list of texts."""
    assert OPENROUTER_KEY, "OPENROUTER_API_KEY not set"
    headers = {"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type": "application/json"}
    payload = {"model": model, "input": texts}
    resp = requests.post(EMBED_URL, json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    # Expecting data['data'] -> list with 'embedding'
    embeddings = [item['embedding'] for item in data.get('data', [])]
    return embeddings

def add_documents(doc_texts, metadatas=None, ids=None):
    """Add documents (pre-split chunks) to Chroma with embeddings."""
    if not doc_texts:
        return
    embeddings = embed_texts(doc_texts)
    # ensure metadatas and ids
    metadatas = metadatas or [{} for _ in doc_texts]
    ids = ids or [str(i) for i in range(len(doc_texts))]
    collection.add(documents=doc_texts, metadatas=metadatas, ids=ids, embeddings=embeddings)
    client.persist()

def query_top_k(query, k=4, model="openai/text-embedding-3-small") -> dict:
    """Embed query, run similarity search, return documents and metadata."""
    q_emb = embed_texts([query], model=model)[0]
    res = collection.query(query_embeddings=[q_emb], n_results=k, include=['documents','metadatas','distances','ids'])
    # result is dict with lists for keys
    return res

def build_prompt(context_docs, question):
    ctx = "\n\n---\n\n".join(context_docs)
    prompt = f"""You are a helpful KnowledgeBase assistant. Use ONLY the context provided to answer the question. If the answer isn't in the context, say 'I don't know'. Keep the answer concise and show a short list of sources at the end."""


    prompt += f"\n\nCONTEXT:\n{ctx}\n\nQUESTION:\n{question}\n\nAnswer:"
    return prompt

def ask_openrouter_chat(prompt, model='openai/gpt-4.1-mini', temperature=0.0):
    assert OPENROUTER_KEY, 'OPENROUTER_API_KEY not set'
    headers = {"Authorization": f"Bearer {OPENROUTER_KEY}", "Content-Type": "application/json"}
    payload = {"model": model, "messages": [{"role":"user","content": prompt}], "temperature": temperature}
    resp = requests.post(CHAT_URL, json=payload, headers=headers, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    # Try to extract assistant content
    if 'choices' in data and len(data['choices'])>0:
        choice = data['choices'][0]
        # OpenRouter often nests message under 'message' or 'message':{'content':...}
        msg = ''
        if isinstance(choice.get('message'), dict):
            msg = choice['message'].get('content','')
        else:
            msg = choice.get('text','') or json.dumps(choice)
        return msg.strip()
    return str(data)

def answer_query(question, k=4):
    # retrieve top k
    res = query_top_k(question, k=k)
    docs = res.get('documents', [[]])[0]
    ids = res.get('ids', [[]])[0]
    metadatas = res.get('metadatas', [[]])[0]
    if not docs:
        return "I couldn't find any documents. Try ingesting first."
    prompt = build_prompt(docs, question)
    ans = ask_openrouter_chat(prompt)
    # attach simple source listing
    sources = [m.get('source','') if isinstance(m, dict) else '' for m in metadatas]
    source_list = '\n'.join([f"- {ids[i]}: {sources[i]}" for i in range(len(ids))])
    return f"{ans}\n\nSources:\n{source_list}"
