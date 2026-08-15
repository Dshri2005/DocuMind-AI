import os
import streamlit as st
from dotenv import load_dotenv
from google.generativeai import GenerativeModel
import google.generativeai as genai

from prompt import SYSTEM_PROMPT
from rag_pipeline import (
    create_vector_store,
    get_pdf_text,
    get_text_chunks,
    load_vector_store,
)

# Load gemini api key from .env file
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
  genai.configure(api_key=GEMINI_API_KEY)

st.set_page_config(
    page_title="DocuMind AI", page_icon="🤖", layout="wide"
)

st.title("DocuMind AI: question your documents")
st.markdown(
    "Upload PDF documents and ask questions grounded strictly in their"
    " content."
)

# Sidebar for document uploading and processing
with st.sidebar:
  st.header("1. Document Upload")
  uploaded_files = st.file_uploader(
      "Choose PDF files", type=["pdf"], accept_multiple_files=True
  )

  if st.button("Process Documents"):
    if uploaded_files:
      with st.spinner("Extracting text and building vector database..."):
        # Extract text & metadata
        raw_docs = get_pdf_text(uploaded_files)
        # Chunk text
        chunks, metadatas = get_text_chunks(raw_docs)
        # Create and save FAISS vector store
        create_vector_store(chunks, metadatas)
        st.success("Documents processed and indexed successfully!")
    else:
      st.warning("Please upload at least one PDF file first.")

  if st.button("Clear Chat"):
    st.session_state.messages = []
    st.rerun()
  st.sidebar.markdown("---")
  st.sidebar.warning(
      "⚠️ **Responsible AI Notice:** Do not claim that every generated answer is"
      " automatically correct. Please ensure users verify high-stakes information"
      " against the original document."
  )
# Initialize chat history in session state
if "messages" not in st.session_state:
  st.session_state.messages = []

# Display chat messages from history
for message in st.session_state.messages:
  with st.chat_message(message["role"]):
    st.markdown(message["content"])

# Handle user chat input
if prompt := st.chat_input("Ask a question about your documents..."):
  st.session_state.messages.append({"role": "user", "content": prompt})
  with st.chat_message("user"):
    st.markdown(prompt)

  with st.chat_message("assistant"):
    with st.spinner("Searching documents and generating answer..."):
      vector_store = load_vector_store()

      if vector_store is None:
        response = (
            "Please upload and process PDF documents using the sidebar first."
        )
        sources = []
      else:
        # Retrieve top relevant chunks
        docs_and_scores = vector_store.similarity_search_with_score(
            prompt, k=5 # top 5 chunks for more context
        )

        context_chunks = []
        sources = []

        for doc, score in docs_and_scores:
          context_chunks.append(doc.page_content)
          sources.append({
              "source": doc.metadata.get("source"),
              "page": doc.metadata.get("page"),
          })

        combined_context = "\n\n---\n\n".join(context_chunks)

        # Format prompt with context and question
        formatted_prompt = SYSTEM_PROMPT.format(
            context=combined_context, question=prompt
        )

        # Call Gemini API
        try:
          model = GenerativeModel("gemini-3.1-flash-lite")
          gemini_response = model.generate_content(formatted_prompt)
          response = gemini_response.text
        except Exception as e:
          response = (
              f"Error generating response from Gemini API: {str(e)}. Please"
              " check your GEMINI_API_KEY in the .env file."
          )

      st.markdown(response)

      # Display sources below the answer
      if sources:
        st.markdown("---")
        st.markdown("**Sources Referenced:**")
        unique_sources = {
            (s["source"], s["page"]) for s in sources if s["source"]
        }
        for src, page in unique_sources:
          st.markdown(
              f"- 📄 **{src}** (Page: `{page}`)", unsafe_allow_html=True
          )

      st.session_state.messages.append(
          {"role": "assistant", "content": response}
      )

  