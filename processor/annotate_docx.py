from docx import Document
from docx.enum.text import WD_COLOR_INDEX
import os

def annotate_doc(doc_path, output_path, comments):
    """
    comments: list of {"paragraph_index": int, "note": str}
    Adds a highlighted run at the end of specified paragraphs.
    """
    doc = Document(doc_path)
    for comment in comments:
        idx = comment.get("paragraph_index", 0)
        note = comment.get("note", "")
        if idx < len(doc.paragraphs):
            run = doc.paragraphs[idx].add_run(f" [REVIEW: {note}]")
            try:
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            except Exception:
                # safe fallback if highlight not available
                pass
    # Ensure parent dirs
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    doc.save(output_path)
