# Simple checklist utilities for incorporation process
INCORPORATION_REQUIRED_DOCS = [
    "Articles of Association",
    "Memorandum of Association",
    "Board Resolution",
    "UBO Declaration Form",
    "Register of Members and Directors"
]

def check_missing(uploaded_types):
    """Return list of missing required documents from uploaded type names."""
    return [doc for doc in INCORPORATION_REQUIRED_DOCS if doc not in uploaded_types]
