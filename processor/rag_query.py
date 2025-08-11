"""
Load the FAISS index built by rag_store.py, retrieve relevant chunks and
call Cohere generate to produce a legal-analysis / red-flag response.
Provides a RAGQuery class with a .query(text, top_k) method.
"""
import os
import pickle
import numpy as np
import faiss
import cohere
from processor.config import (
    COHERE_API_KEY,
    VECTORSTORE_DIR,
    FAISS_INDEX_FILE,
    METADATA_FILE,
    COHERE_EMBED_MODEL,
    COHERE_GEN_MODEL,
)
from typing import Optional

# Cohere client
_co = cohere.Client(COHERE_API_KEY)

def vectorstore_exists():
    idx_path = os.path.join(VECTORSTORE_DIR, FAISS_INDEX_FILE)
    meta_path = os.path.join(VECTORSTORE_DIR, METADATA_FILE)
    return os.path.exists(idx_path) and os.path.exists(meta_path)

class RAGQuery:
    def __init__(self):
        if not vectorstore_exists():
            raise FileNotFoundError("Vectorstore not found. Run processor/rag_store.py first.")
        # load index and metadata
        self.index = faiss.read_index(os.path.join(VECTORSTORE_DIR, FAISS_INDEX_FILE))
        with open(os.path.join(VECTORSTORE_DIR, METADATA_FILE), "rb") as f:
            self.metadata = pickle.load(f)  # list of dicts with text/source...
        # dimension check is not strictly necessary because embeddings created same way
        # store texts for quick access
        self.texts = [m["text"] for m in self.metadata]

    def _embed(self, texts):
        resp = _co.embed(model=COHERE_EMBED_MODEL, texts=texts)
        embs = np.array(resp.embeddings).astype("float32")
        norms = np.linalg.norm(embs, axis=1, keepdims=True)
        norms[norms==0] = 1.0
        embs = embs / norms
        return embs

    def retrieve(self, query: str, k: int = 3):
        q_emb = self._embed([query])[0].astype("float32")
        q_emb = np.expand_dims(q_emb, axis=0)
        D, I = self.index.search(q_emb, k)
        results = []
        for idx in I[0]:
            if idx < len(self.metadata):
                results.append(self.metadata[idx])
        return results

    def query(self, text: str, top_k: int = 3) -> Optional[str]:
        """
        Given document text, retrieve related reference chunks and ask Cohere
        to analyze the doc for ADGM-specific red flags and suggestions.
        Returns a string analysis (or None if no substantive findings).
        """
        retrieved = self.retrieve(text, k=top_k)
        if not retrieved:
            return None

        # combine retrieved text and prompt the generator
        sources_text = "\n\n---\n\n".join([f"Source: {r['source']}\n\n{r['text']}" for r in retrieved])

        prompt = f"""
You are a legal assistant expert in Abu Dhabi Global Market (ADGM) company law compliance.

Given the following document text to analyze (DELIMITED by triple backticks), and the following reference excerpts from ADGM reference documents (below), produce:
- A short list of specific red flags or compliance issues in the document (if any).
- For each issue, a concise suggested remediation clause or next step.
- If nothing materially problematic is found, respond "No issues detected."

Document to analyze:
"""