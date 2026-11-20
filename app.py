import streamlit as st

from utils.loader import (
    load_pdf,
    load_text,
    load_url,
    chunk_text
)

from utils.embedder import (
    embed_chunks,
    embed_query
)

from utils.retriever import (
    create_index,
    retrieve
)

from qa_chain import (
    build_model,
    answer_question
)

# ----------------------------------
# Page Config
# ----------------------------------

st.set_page_config(
    page_title="Tillu RAG Assistant",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Tillu RAG Assistant")
st.caption("Upload a PDF/TXT and ask questions about it.")

# ----------------------------------
# Session State
# ----------------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "chunks" not in st.session_state:
    st.session_state.chunks = []

if "index" not in st.session_state:
    st.session_state.index = None

if "processed_source" not in st.session_state:
    st.session_state.processed_source = None

# ----------------------------------
# Sidebar
# ----------------------------------

with st.sidebar:

    st.header("Configuration")

    api_key = st.text_input(
        "Groq API Key",
        type="password"
    )

    model_name = st.selectbox(
        "Model",
        [
            "llama-3.1-8b-instant",
            "llama-3.3-70b-versatile",
            "gemma2-9b-it"
        ]
    )

    st.subheader("Data Source")
    source_type = st.radio("Choose Source:", ["File Upload", "Web Link"])

    if "current_source_type" not in st.session_state:
        st.session_state.current_source_type = source_type

    if st.session_state.current_source_type != source_type:
        st.session_state.current_source_type = source_type
        st.session_state.index = None
        st.session_state.chunks = []
        st.session_state.processed_source = None

    if source_type == "File Upload":
        uploaded_file = st.file_uploader(
            "Upload PDF/TXT",
            type=["pdf", "txt"]
        )

        if uploaded_file:
            file_identifier = f"file_{uploaded_file.name}_{uploaded_file.size}"
            if st.session_state.processed_source != file_identifier:
                with st.spinner("Processing file..."):
                    try:
                        if uploaded_file.type == "application/pdf":
                            raw_text = load_pdf(uploaded_file)
                        else:
                            raw_text = load_text(uploaded_file)

                        chunks = chunk_text(
                            raw_text,
                            chunk_size=300,
                            overlap=50
                        )

                        embeddings = embed_chunks(chunks)

                        index = create_index(
                            embeddings
                        )

                        st.session_state.chunks = chunks
                        st.session_state.index = index
                        st.session_state.processed_source = file_identifier

                        st.success(
                            f"Loaded {len(chunks)} chunks successfully."
                        )

                    except Exception as e:
                        st.error(
                            f"Error processing document: {e}"
                        )
    else:
        url_input = st.text_input(
            "Enter Web Link (URL)",
            placeholder="https://example.com"
        )

        if url_input:
            url_identifier = f"url_{url_input}"
            if st.session_state.processed_source != url_identifier:
                with st.spinner("Scraping and processing URL..."):
                    try:
                        raw_text = load_url(url_input)
                        if not raw_text.strip():
                            raise ValueError("No text content could be extracted from the URL.")

                        chunks = chunk_text(
                            raw_text,
                            chunk_size=300,
                            overlap=50
                        )

                        embeddings = embed_chunks(chunks)

                        index = create_index(
                            embeddings
                        )

                        st.session_state.chunks = chunks
                        st.session_state.index = index
                        st.session_state.processed_source = url_identifier

                        st.success(
                            f"Loaded {len(chunks)} chunks successfully."
                        )

                    except Exception as e:
                        st.error(
                            f"Error processing URL: {e}"
                        )

    st.divider()

    if st.button("🗑️ Clear Conversation"):

        st.session_state.messages = []

        st.rerun()

# ----------------------------------
# Chat History
# ----------------------------------

for message in st.session_state.messages:

    with st.chat_message(
            message["role"]
    ):
        st.markdown(
            message["content"]
        )

# ----------------------------------
# Chat Input
# ----------------------------------

prompt = st.chat_input(
    "Ask a question about the document..."
)

if prompt:

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt
        }
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    # ------------------------------
    # Validation
    # ------------------------------

    if not api_key:

        answer = "Please enter your Groq API key."

    elif st.session_state.index is None:

        answer = "Please upload a PDF or TXT file first."

    else:

        try:

            # ----------------------
            # Retrieval
            # ----------------------

            query_embedding = embed_query(
                prompt
            )

            retrieved_chunks = retrieve(
                query_embedding,
                st.session_state.index,
                st.session_state.chunks,
                k=3
            )

            context = "\n\n".join(
                retrieved_chunks
            )

            # ----------------------
            # LLM
            # ----------------------

            model = build_model(
                api_key,
                model_name
            )

            answer = answer_question(
                model,
                prompt,
                context,
                st.session_state.messages[-6:-1]
            )

        except Exception as e:

            answer = f"Error: {str(e)}"

    # ------------------------------
    # Assistant Response
    # ------------------------------

    with st.chat_message("assistant"):

        st.markdown(answer)

        if (
            st.session_state.index is not None
            and "retrieved_chunks" in locals()
        ):

            with st.expander(
                "Retrieved Chunks Used"
            ):

                for i, chunk in enumerate(
                        retrieved_chunks,
                        start=1
                ):

                    st.markdown(
                        f"### Chunk {i}"
                    )

                    st.write(
                        chunk[:1000]
                    )

    st.session_state.messages.append(
        {
            "role": "assistant",
            "content": answer
        }
    )