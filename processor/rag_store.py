"""
Builds a FAISS index of reference documents using Cohere embeddings.
Saves index and metadata for later RAG queries.
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import os
import pickle
import numpy as np
import faiss
from docx import Document as DocxDocument
from processor.config import (
    COHERE_API_KEY,
    REFERENCE_DOCS_DIR,
    VECTORSTORE_DIR,
    FAISS_INDEX_FILE,
    METADATA_FILE,
    COHERE_EMBED_MODEL,
)
import cohere

os.makedirs(VECTORSTORE_DIR, exist_ok=True)

def extract_text_from_docx(docx_path):
    doc = DocxDocument(docx_path)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    return "\n".join(paragraphs)

def chunk_text(text, chunk_size=800, overlap=100):
    words = text.split()
    chunks = []
    i = 0
    while i < len(words):
        chunk = words[i:i+chunk_size]
        chunks.append(" ".join(chunk))
        i += chunk_size - overlap
    return chunks

def build_vectorstore():
    co = cohere.Client(COHERE_API_KEY)

    docs = []
    # iterate docx files in REFERENCE_DOCS_DIR
    for fn in os.listdir(REFERENCE_DOCS_DIR):
        if fn.lower().endswith(".docx"):
            path = os.path.join(REFERENCE_DOCS_DIR, fn)
            text = extract_text_from_docx(path)
            if text:
                chunks = chunk_text(text)
                for idx, c in enumerate(chunks):
                    docs.append({"text": c, "source": fn, "chunk_index": idx})

    if not docs:
        print("No reference documents found to build vectorstore.")
        return

    texts = [d["text"] for d in docs]
    # embed in batches (cohere embed supports many texts)
    batch_size = 64
    embeddings = []
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i+batch_size]
        resp = co.embed(model=COHERE_EMBED_MODEL, texts=batch)
        embeddings.extend(resp.embeddings)

    # convert to numpy and normalize to unit length (for cosine via inner product)
    X = np.array(embeddings).astype("float32")
    # normalize
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms==0] = 1.0
    X = X / norms

    d = X.shape[1]
    index = faiss.IndexFlatIP(d)  # inner product on normalized vectors = cosine similarity
    index.add(X)

    # save index
    faiss.write_index(index, os.path.join(VECTORSTORE_DIR, FAISS_INDEX_FILE))

    # save metadata list (docs)
    with open(os.path.join(VECTORSTORE_DIR, METADATA_FILE), "wb") as f:
        pickle.dump(docs, f)

    print(f"Vectorstore built and saved to {VECTORSTORE_DIR}")

if __name__ == "__main__":
    build_vectorstore()
