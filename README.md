# ADGM Corporate Agent - Enhanced Review (Cohere + FAISS RAG)

## Project Overview

This project implements an intelligent AI-powered legal assistant called **Corporate Agent** designed for document review and compliance checking under the Abu Dhabi Global Market (ADGM) jurisdiction.

The Corporate Agent helps users upload `.docx` legal documents related to company incorporation, performs compliance checks against ADGM regulations, detects red flags, annotates documents with comments, and generates detailed reports.

The system uses Retrieval-Augmented Generation (RAG) with Cohere embeddings and a FAISS vector store for efficient document similarity search and legal analysis.

---

## Features

- Upload one or multiple `.docx` legal documents.
- Automatic document type identification for common ADGM documents.
- Checklist verification against mandatory ADGM incorporation documents.
- Red flag detection including missing clauses, jurisdiction errors, and formatting issues.
- Inline annotation/comments inserted in `.docx` files for flagged issues.
- Downloadable marked-up `.docx` file showing review comments.
- Structured JSON report summarizing missing documents and compliance issues.
- Uses Cohere embeddings with FAISS vector store for reference document retrieval.
- Simple Gradio web UI for uploading, reviewing, and downloading documents.

---

## Setup Instructions

### Prerequisites

- Python 3.8 or higher
- Git (optional, for cloning repo)
- Cohere API key (sign up at [https://cohere.ai/](https://cohere.ai/) and get an API key)

### Installation

1. Clone this repository (or download zip):

```bash


2.Create and activate a virtual environment (recommended):

python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

3.Install required Python packages:
pip install -r requirements.txt

4.Set your Cohere API key as environment variable:
On Windows:
set COHERE_API_KEY=your_cohere_api_key_here
On macOS/Linux:

5.export COHERE_API_KEY=your_cohere_api_key_here
Alternatively, you can hardcode your API key in processor/config.py (not recommended for production).
Build the vectorstore (run once):
python processor/rag_store.py

6.Launch the Gradio app:
python app.py


Usage
Open the provided local URL (usually http://127.0.0.1:7860) in your browser.

Upload one or more .docx legal documents related to ADGM company incorporation.

Click Submit to run compliance checks.

View the structured JSON report, download the annotated reviewed document, and see a summary message.

Use the tool to verify if all required documents are uploaded and identify legal red flags.

7.Project Structure

├── app.py
├── requirements.txt
├── generate_test_docs.py   # optional (we already had one)
├── processor/
│   ├── parse_docx.py
│   ├── checklist.py
│   ├── redflags.py
│   ├── annotate_docx.py
│   ├── rag_store.py
│   └── rag_query.py
├── data/
│   └── reference_docs/     # put Data Sources.pdf and other ADGM docs here
└── outputs/
    ├── reviewed_docs/
    └── vectorstore/  


git clone https://github.com/your_github_username/corporate-agent.git
cd corporate-agent
