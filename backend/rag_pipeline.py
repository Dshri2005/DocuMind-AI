import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from pypdf import PdfReader

# persistent storage directory for FAISS
DB_FAISS_PATH = "vector_store/saved_index"


def get_pdf_text(pdf_docs):
  """Extracts text and page metadata from uploaded PDF files."""
  docs = []
  for pdf in pdf_docs:
    pdf_reader = PdfReader(pdf)
    for page_num, page in enumerate(pdf_reader.pages):
      text = page.extract_text()
      if text:
        docs.append({
            "text": text,
            "source": pdf.name,
            "page": page_num + 1,
        })
  return docs


def get_text_chunks(raw_docs):
  """Splits extracted text into smaller chunks with overlap."""
  text_splitter = RecursiveCharacterTextSplitter(
      chunk_size=800, chunk_overlap=150, length_function=len
  )

  chunks = []
  metadatas = []

  for doc in raw_docs:
    splits = text_splitter.split_text(doc["text"])
    for split in splits:
      chunks.append(split)
      metadatas.append({"source": doc["source"], "page": doc["page"]})

  return chunks, metadatas


def create_vector_store(chunks, metadatas):
  """Generates embeddings using Sentence Transformers and stores them in FAISS."""
  embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

  # Create FAISS vector database from texts and metadata
  vector_store = FAISS.from_texts(chunks, embeddings, metadatas=metadatas)

  # Save locally
  os.makedirs(DB_FAISS_PATH, exist_ok=True)
  vector_store.save_local(DB_FAISS_PATH)
  return vector_store


def load_vector_store():
  """Loads the saved FAISS vector store from disk."""
  embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
  if os.path.exists(DB_FAISS_PATH):
    return FAISS.load_local(
        DB_FAISS_PATH, embeddings, allow_dangerous_deserialization=True
    )
  return None