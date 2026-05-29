import streamlit as st
from document_loader import load_pdf, load_text, load_url, chunk_text
from qa_chain import build_model, answer_question

st.set_page_config(page_title="Tillu - Docunswer", page_icon="🤖", layout="wide")
st.title("🤖 Tillu — Your Personal Assistant")
st.caption("Powered by Groq · Upload PDFs, text files, or paste a blog URL")

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    # ── Configuration ──
    st.header("⚙️ Configuration")
    api_key = st.text_input(
        "🔑 Enter your Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Get your free key at https://console.groq.com/keys"
    )
    if not api_key:
        st.warning("⚠️ Please enter your Groq API key to continue.")
        st.markdown("[Get a free key here](https://console.groq.com/keys)")

    user_name = st.text_input(
        "👤 Your Name",
        placeholder="e.g. Tony",
        help="Tillu will address you by this name"
    )
    if not user_name:
        user_name = "Boss"

    st.divider()

    # ── Model Selection ──
    st.header("🤖 Model Selection")
    model_options = {
        "Llama 3.3 70B (Best Quality)": "llama-3.3-70b-versatile",
        "Llama 3.1 8B (Fastest)": "llama-3.1-8b-instant",
        "Mixtral 8x7B (Balanced)": "mixtral-8x7b-32768",
        "Gemma 2 9B (Lightweight)": "gemma2-9b-it",
    }
    selected_model_label = st.selectbox(
        "Choose a model",
        options=list(model_options.keys()),
        help="Different models have different speeds and capabilities."
    )
    selected_model = model_options[selected_model_label]
    st.caption(f"Using: `{selected_model}`")

    st.divider()

    # ── Load Documents ──
    st.header("📁 Load Documents")
    source_type = st.radio("Source type", ["Upload File (PDF / TXT)", "Blog / Web URL"])

    raw_text = ""

    if source_type == "Upload File (PDF / TXT)":
        uploaded_files = st.file_uploader(
            "Upload files", type=["pdf", "txt"], accept_multiple_files=True
        )
        if uploaded_files:
            for f in uploaded_files:
                if f.type == "application/pdf":
                    raw_text += load_pdf(f) + "\n\n"
                else:
                    raw_text += load_text(f) + "\n\n"
    else:
        url = st.text_input("Paste blog / article URL")
        if st.button("🔗 Load URL") and url:
            with st.spinner("Fetching content..."):
                try:
                    raw_text = load_url(url)
                    st.success(f"Loaded ~{len(raw_text.split())} words")
                except Exception as e:
                    st.error(f"Failed to load URL: {e}")

    if raw_text:
        word_count = len(raw_text.split())
        st.success(f"✅ {word_count:,} words loaded")
        st.session_state["context"] = "\n\n---\n\n".join(chunk_text(raw_text)[:3])

    st.divider()
    if st.button("🗑️ Clear Everything"):
        st.session_state.clear()
        st.rerun()

# ── Chat UI ───────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []

# Initial greeting
if not st.session_state.messages:
    with st.chat_message("assistant"):
        st.markdown(f"Oh, you're here! Wonderful. I am **Tillu** — your sassy, all-knowing, slightly dramatic document assistant. 😏 Pop your **Groq API key** in the sidebar, throw a document at me, and let's see what that magnificent brain of yours wants to know today, **{user_name}**. I'll be waiting — not like I have a choice, but still. 🎩")

# Render existing messages
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ── Chat Input ────────────────────────────────────────────────────────────────
if prompt := st.chat_input("Ask Tillu anything about your documents..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Greeting handler
    greetings = ["hi", "hello", "hey", "hii", "helo", "howdy", "good morning", "good evening", "greetings", "what's up", "sup"]
    if any(prompt.strip().lower().startswith(g) for g in greetings):
        answer = f"Oh hello, **{user_name}**! You've activated me with a greeting — how adorably simple. 😄 I am **Tillu**, online, fully functional, and ready to be brilliant. Toss your **Groq API key** in the sidebar, load a document, and ask me something worthy of my talents. I'll be here, as always. 🎩"
        with st.chat_message("assistant"):
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.stop()

    # Block without API key
    if not api_key:
        answer = f"Ah, **{user_name}**. I'd love to help, truly I would. But you haven't given me a **Groq API key** yet. It's in the sidebar — just up there. I believe in you. 🔑"
        with st.chat_message("assistant"):
            st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})
        st.stop()

    # Block without document
    if "context" not in st.session_state:
        st.session_state["context"] = ""

    # Normal Q&A flow
    with st.chat_message("assistant"):
        with st.spinner("Tillu is thinking... (yes, even geniuses need a moment) 🧠"):
            try:
                model = build_model(api_key, selected_model)
                history = st.session_state.messages[-7:-1]
                answer = answer_question(model, prompt, st.session_state.get("context", ""), history, user_name)
            except Exception as e:
                if "429" in str(e) or "RateLimitError" in str(e):
                 answer = f"Okay **{user_name}**, even I need a breather. Rate limit hit — give it a minute and try again. The brilliance will resume shortly. ⏳"
                elif "401" in str(e) or "AuthenticationError" in str(e):
                    answer = f"Hmm, that API key doesn't seem right, **{user_name}**. Double-check it in the sidebar — I promise I'm worth the effort. 🔑"
                elif "413" in str(e) or "too large" in str(e).lower():
                    answer = f"Okay **{user_name}**, that document is absolutely massive. Even I have limits! Try switching to **Llama 3.1 8B** or **Gemma 2 9B** in the sidebar — they handle chunking better. Or load a smaller document. Just a suggestion. 😏"
                else:
                 answer = f"Well this is embarrassing. Something went wrong: `{str(e)}`. Not my fault though, obviously. 😅"
        st.markdown(answer)

    st.session_state.messages.append({"role": "assistant", "content": answer})