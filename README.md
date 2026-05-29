# Tillu RAG Assistant

## What document did you use and why?

I used a PDF/TXT document uploaded by the user as the knowledge source. The application is designed to work with any document and answer questions based only on the uploaded content.

## How does your chunking work?

The document text is split into overlapping chunks of approximately 300 words with a 50-word overlap. Overlapping chunks help preserve context between neighboring sections and improve retrieval quality.

Example:

Chunk 1: Words 1–300

Chunk 2: Words 251–550

Chunk 3: Words 501–800

This prevents important information from being lost at chunk boundaries.

## Which embedding model did you use?

Sentence Transformers:

sentence-transformers/all-MiniLM-L6-v2

This model generates dense vector embeddings for document chunks and user queries.

## Which vector database did you use?

FAISS (Facebook AI Similarity Search)

FAISS stores document embeddings and performs efficient similarity search to retrieve the most relevant chunks for each user query.

## How to run locally

1. Clone the repository

git clone <repository-url>

cd DOCUNSWER-TILLU

2. Install dependencies

pip install -r requirements.txt

3. Run the Streamlit application

streamlit run app.py

4. Enter your Groq API key

5. Upload a PDF or TXT file

6. Start asking questions about the document

## Screenshot

Add a screenshot of the running application inside:

screenshots/demo.png

The screenshot should show:

* Uploaded document
* User question
* Assistant answer
* Retrieved chunks panel

## What would you improve with more time?

* Semantic chunking using LangChain splitters
* Hybrid retrieval (BM25 + Vector Search)
* ChromaDB persistent storage
* Telugu language support
* Streaming token responses
* Source citations with chunk references
* Multi-document retrieval
* Conversation memory summarization
