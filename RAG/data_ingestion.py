"""Builds the FAISS index with one chunk (or a few) per section of each Act.
Run from the project folder: python RAG/data_ingestion.py"""
import os
import re

import pymupdf
from langchain_community.embeddings import FastEmbedEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

RAG_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(RAG_DIR, "data")
DB_DIR = os.path.join(RAG_DIR, "legal_faiss_db")

ACT_NAMES = {
    "companies": "Companies Act, 2013",
    "contract": "Indian Contract Act, 1872",
    "digital": "Digital Personal Data Protection Act, 2023",
    "it act": "Information Technology Act, 2000",
}

# A new line that starts like "27. " or "43A. " or "2[72A. "
SECTION_START = re.compile(r'(?m)^[ \t]*(?:\d{1,2}\[)?(\d{1,3}[A-Z]{0,2})\.[ \t]*(?=\s?[A-Z(“"\[])')
# Amendment footnotes also start with a number, so remove those lines first
FOOTNOTE = re.compile(r'(?m)^[ \t]*\d{1,2}\.[ \t]*(Subs|Ins|Omitted|Rep|The words|The word|Added|Renumbered|The (?:\w+ )?[Pp]roviso)\b.*$')


def act_name(filename):
    return next((name for key, name in ACT_NAMES.items() if key in filename.lower()), filename)


def build_chunks():
    splitter = RecursiveCharacterTextSplitter(chunk_size=900, chunk_overlap=150)
    chunks = []
    for filename in sorted(os.listdir(DATA_DIR)):
        if not filename.lower().endswith(".pdf"):
            continue
        with pymupdf.open(os.path.join(DATA_DIR, filename)) as pdf:
            text = FOOTNOTE.sub("", "\n".join(page.get_text() for page in pdf))

        starts = list(SECTION_START.finditer(text))
        pieces = [("", text[:starts[0].start()] if starts else text)]
        for i, match in enumerate(starts):
            end = starts[i + 1].start() if i + 1 < len(starts) else len(text)
            pieces.append((match.group(1), text[match.start():end]))

        before = len(chunks)
        for number, body in pieces:
            body = body.strip()
            if len(body) < 100:  # contents-page entries and stray headings
                continue
            header = act_name(filename)
            if number:
                title = " ".join(body.split())[len(number) + 1:120]
                header += f", Section {number}: {re.split(r'[.—] ', title.strip(' .'))[0][:90]}"
            for part in splitter.split_text(body):
                chunks.append(Document(page_content=f"{header}\n{part}",
                                       metadata={"source": filename, "section": number}))
        print(f"{filename}: {len(chunks) - before} chunks")
    return chunks


def main():
    chunks = build_chunks()
    print(f"{len(chunks)} chunks. Creating embeddings...")
    embeddings = FastEmbedEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")
    FAISS.from_documents(chunks, embeddings).save_local(DB_DIR)  # replaces the old index
    print("Done. Index saved to", DB_DIR)


if __name__ == "__main__":
    main()