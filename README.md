# DocuMind AI: Question Your Documents

A reliable Retrieval-Augmented Generation (RAG) application that allows users to upload PDF documents and ask questions in natural language. The system retrieves relevant passages from the uploaded documents and generates grounded answers using the Gemini API.

## 🎯 Features

- **PDF Knowledge Base:** Upload one or multiple PDFs to act as the chatbot's knowledge base
- **Grounded Answers:** Answers are generated based *only* on the provided document context
- **Source Attribution:** Displays the source document and page number for every answer provided
- **Persistent Storage:** Uses FAISS for local vector storage, allowing the chatbot to remember documents even after restarting
- **Responsible AI:** Includes guardrails to refuse questions when information is not found in the documents
- **Exam Preparation:** Helps users prepare for tests based on the provided documentation

## 📁 Project Structure

```
DocuMind_AI/
├── README.md                 # This file
└── backend/
    ├── app.py                # Streamlit user interface
    ├── rag_pipeline.py       # RAG logic (PDF processing, embedding, FAISS)
    ├── prompt.py             # System prompt and guardrails
    ├── requirements.txt      # Project dependencies
    ├── .env                  # API keys (not included in repo)
    └── vector_store/
        └── saved_index/
            └── index.faiss   # Persistent FAISS vector index
```

## 🚀 Quick Start

### Prerequisites

- Python 3.9 or higher
- An active [Gemini API Key](https://aistudio.google.com/api-keys) from Google AI Studio

### Installation

1. **Navigate to the backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment:**
   
   **Windows:**
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
   
   **macOS/Linux:**
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

1. **Create a `.env` file** inside the `backend` directory
2. **Add your Gemini API key:**
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   ```

### Running the Application

Start the Streamlit server:
```bash
streamlit run app.py
```

Open your browser and navigate to `http://localhost:8501` to access the application.

## 🔄 How It Works

1. **Upload:** User uploads PDFs through the sidebar interface
2. **Process:** System extracts text using `pypdf`, splits it into manageable chunks with overlap
3. **Embed:** Text chunks are converted to embeddings using Sentence Transformers
4. **Index:** Embeddings are stored in a FAISS vector database for fast retrieval
5. **Retrieve:** When a user asks a question, the system performs semantic search to find the top 5 most relevant chunks
6. **Generate:** The question and retrieved context are sent to the Gemini API with strict instructions to remain grounded
7. **Cite:** Sources and page numbers are displayed beneath the generated response

## 🛠️ Technology Stack

- **[Streamlit](https://streamlit.io/)** - Interactive web UI framework
- **[LangChain](https://www.langchain.com/)** - RAG framework and utilities
- **[Google Gemini API](https://ai.google.dev/)** - Large Language Model for answer generation
- **[FAISS](https://github.com/facebookresearch/faiss)** - Efficient vector similarity search
- **[pypdf](https://github.com/py-pdf/pypdf)** - PDF text extraction
- **[Sentence Transformers](https://www.sbert.net/)** - Embedding model (all-MiniLM-L6-v2)
- **[python-dotenv](https://github.com/theskumar/python-dotenv)** - Environment variable management

## ⚠️ Important Notes

- The system is designed to provide answers **grounded strictly in the uploaded documents**
- For high-stakes information, always verify answers against the original documents
- Do not assume every generated answer is automatically correct
- The system will explicitly state when information cannot be found in the documents

## 📝 License

This project is open source. Feel free to fork and contribute!