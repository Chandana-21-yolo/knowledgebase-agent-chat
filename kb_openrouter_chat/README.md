# KnowledgeBase Agent — OpenRouter Chat-Style (No LangChain)

This repository implements a Streamlit KnowledgeBase Agent (chat-style UI) that:
- Ingests PDFs and TXT files into ChromaDB
- Uses OpenRouter for embeddings and chat completions via the OpenAI-compatible endpoints
- Does not use LangChain (avoids dependency/version issues)
- Chat-style UI with message history and simple source listing

## Required Secrets (Streamlit Secrets or .env in TOML)
```
OPENROUTER_API_KEY="sk-or-..."
CHROMA_PERSIST_DIR="./chromadb_data"
```

> Note: We use OpenRouter for both embeddings and chat. If you only have an OpenRouter key, set both `OPENROUTER_API_KEY` and `OPENAI_API_KEY` to the same value (some libraries expect `OPENAI_API_KEY` to exist).

## Quick start (local)
1. Install dependencies:
```
pip install -r requirements.txt
```
2. Add your secrets (create a `.env` file or set Streamlit Secrets)
3. Put documents into `./docs` or upload via the Streamlit UI
4. Ingest documents:
```
python ingest.py
```
5. Run the app:
```
streamlit run streamlit_app.py
```

## Deploy (Streamlit Cloud)
- Push this repo to GitHub.
- Create a new Streamlit app and point `Main file` to `streamlit_app.py`.
- Add Secrets (TOML) in Streamlit Settings:
```
OPENROUTER_API_KEY="sk-or-..."
CHROMA_PERSIST_DIR="./chromadb_data"
```
- Deploy.

