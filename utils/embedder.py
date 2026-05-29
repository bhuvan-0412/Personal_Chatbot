from sentence_transformers import SentenceTransformer

embedding_model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2"
)

def embed_chunks(chunks):
    return embedding_model.encode(chunks)

def embed_query(query):
    return embedding_model.encode([query])