# Central config used by RAG store and query
# Replace with your Cohere key or set env var and change this file accordingly.
COHERE_API_KEY = "CWkNs1qS2zDgw0obiyPK0k63qyj593GNmI4rThqm"  # <--- Replace with your key
# Directory with reference docs (.docx)
REFERENCE_DOCS_DIR = "data/reference_docs"
# Vectorstore folder (index + metadata)
VECTORSTORE_DIR = "outputs/vectorstore/faiss_index"
# FAISS index filename
FAISS_INDEX_FILE = "index.faiss"
# Metadata filename
METADATA_FILE = "index_metadata.pkl"
# Embedding model to use with Cohere
COHERE_EMBED_MODEL = "embed-english-v2.0"
# Generation model used for summarization/analysis
COHERE_GEN_MODEL = "command"  # change if needed
