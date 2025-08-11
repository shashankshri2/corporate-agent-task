import gradio as gr
import os
import uuid
from processor.parse_docx import extract_text_from_docx
from processor.checklist import check_missing, INCORPORATION_REQUIRED_DOCS
from processor.redflags import detect_redflags, run_simple_checks, run_rag_checks
from processor.annotate_docx import annotate_doc
from processor.rag_query import vectorstore_exists, RAGQuery

# outputs directory
OUTPUT_DIR = "outputs/reviewed_docs"
os.makedirs(OUTPUT_DIR, exist_ok=True)

# try to create RAG object if available
RAG = None
if vectorstore_exists():
    try:
        RAG = RAGQuery()
    except Exception as e:
        print("RAG initialization error:", e)
        RAG = None

def infer_doc_type_simple(text):
    """Lightweight keyword-based inference used for checklist matching"""
    t = text.lower()
    if "articles of association" in t or "aoa" in t or "articles" in t:
        return "Articles of Association"
    if "memorandum of association" in t or "moa" in t or "memorandum" in t:
        return "Memorandum of Association"
    if "register of members" in t or "register of directors" in t:
        return "Register of Members and Directors"
    if "board resolution" in t:
        return "Board Resolution"
    if "ubo" in t or "ultimate beneficial owner" in t:
        return "UBO Declaration Form"
    return "Unknown"

def review_docs(files):
    if not files:
        return {"error": "No files uploaded"}, None, None, "Please upload at least one .docx file."

    if not isinstance(files, list):
        files = [files]

    uploaded_types = []
    all_issues = []
    annotated_paths = []
    original_paths = []

    for f in files:
        fpath = f  # Gradio provides filepath
        original_paths.append(fpath)  # Save original as "before"
        text = extract_text_from_docx(fpath)
        doc_type = infer_doc_type_simple(text)
        uploaded_types.append(doc_type)

        # Run simple checks
        issues = run_simple_checks(text)

        # Run RAG analysis if available
        rag_issue_text = None
        if RAG:
            try:
                rag_issue_text = RAG.query(text, top_k=3)
            except Exception as e:
                rag_issue_text = f"RAG analysis failed: {e}"

        if rag_issue_text:
            issues.append({"issue": rag_issue_text, "severity": "Medium"})

        # Prepare detailed issues list
        detailed = []
        for it in issues:
            detailed.append({
                "document": doc_type,
                "issue": it.get("issue", str(it)),
                "severity": it.get("severity", "Medium"),
                "suggestion": it.get("suggestion", "Review and update per ADGM regulation")
            })

        all_issues.extend(detailed)

        # Annotate doc with notes if issues found
        if detailed:
            note = "; ".join([d["issue"] for d in detailed])
            out_name = f"{doc_type or 'document'}_{uuid.uuid4().hex[:8]}_reviewed.docx"
            out_path = os.path.join(OUTPUT_DIR, out_name)
            annotate_doc(fpath, out_path, [{"paragraph_index": 0, "note": note}])
            annotated_paths.append(out_path)
        else:
            annotated_paths.append(None)

    # Check missing mandatory docs
    missing = check_missing(uploaded_types)

    process_name = "Company Incorporation"
    summary_msg = f"It appears you are attempting {process_name}. You uploaded {len(uploaded_types)} document(s). "
    if missing:
        summary_msg += f"Missing documents: {', '.join(missing)}."
    else:
        summary_msg += "All mandatory documents appear to be uploaded."

    if all_issues:
        summary_msg += f" Found {len(all_issues)} issue(s)."

    report = {
        "process": process_name,
        "documents_uploaded": len(uploaded_types),
        "required_documents": len(INCORPORATION_REQUIRED_DOCS),
        "missing_documents": missing,
        "issues_found": all_issues
    }

    # First annotated doc for download (if any)
    download_annotated = None
    for p in annotated_paths:
        if p:
            download_annotated = p
            break

    # First original doc for download ("before")
    download_original = original_paths[0] if original_paths else None

    return report, download_original, download_annotated, summary_msg

iface = gr.Interface(
    fn=review_docs,
    inputs=gr.File(file_types=[".docx"], file_count="multiple", type="filepath", label="Upload one or more DOCX files"),
    outputs=[
        gr.JSON(label="Structured Compliance Report"),
        gr.File(label="Download Original Document (Before)"),      # Before file
        gr.File(label="Download Annotated Document (After)"),     # After file
        gr.Textbox(label="Summary", interactive=False)
    ],
    title="ADGM Corporate Agent - Enhanced Review (Cohere + FAISS RAG)",
    description="Upload multiple .docx files for ADGM company incorporation compliance checks. Returns detailed report, annotated doc, and summary."
)

if __name__ == "__main__":
    iface.launch()
