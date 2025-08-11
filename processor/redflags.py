"""
Simple heuristic red-flag checks + optional RAG integration.
If vectorstore exists, RAG will be used for deeper analysis.
"""
import re
from processor.parse_docx import extract_text_from_docx
from processor.rag_query import RAGQuery, vectorstore_exists

# run simple syntactic/keyword checks
def run_simple_checks(text):
    issues = []
    t = text.lower()

    # jurisdiction check
    if "adgm" not in t:
        if "federal court" in t or "uae federal" in t:
            issues.append({"issue": "Incorrect jurisdiction (references UAE Federal Courts)", "severity": "High"})
        else:
            issues.append({"issue": "No jurisdiction specified (should reference ADGM)", "severity": "High"})

    # missing signature blocks
    if not re.search(r"\b(signature|signed)\b", t):
        issues.append({"issue": "No obvious signatory or signature block found", "severity": "Medium"})

    # ambiguous language heuristic
    if re.search(r"\b\d+\s*:\s*shall\b", t) is None and "shall" not in t:
        # not a strong rule, but note if statutory words missing
        issues.append({"issue": "No instances of 'shall' found — check binding language", "severity": "Low"})

    # contradictory statements example
    if "non-binding" in t:
        issues.append({"issue": "Contains 'non-binding' language — may reduce enforceability", "severity": "Medium"})

    return issues

# Run deeper RAG analysis if vectorstore exists
def run_rag_checks(text, top_k=3):
    if not vectorstore_exists():
        return None
    rag = RAGQuery()
    return rag.query(text, top_k=top_k)

# Exposed function combining both
def detect_redflags(text):
    issues = run_simple_checks(text)
    # call RAG to get additional findings (string response)
    rag_result = run_rag_checks(text)
    rag_issues = []
    if rag_result:
        # rag_result is a string; we append as one issue
        rag_issues.append({"issue": rag_result, "severity": "Medium"})
    return issues + rag_issues
