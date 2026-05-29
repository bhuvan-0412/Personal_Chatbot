import PyPDF2
import requests
from bs4 import BeautifulSoup
import io

def load_pdf(uploaded_file) -> str:
    reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
    return "\n\n".join(page.extract_text() for page in reader.pages if page.extract_text())

def load_text(uploaded_file) -> str:
    return uploaded_file.read().decode("utf-8")

def load_url(url: str) -> str:
    resp = requests.get(url, timeout=10)
    soup = BeautifulSoup(resp.text, "html.parser")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()
    return soup.get_text(separator="\n", strip=True)

def chunk_text(text: str, max_words: int = 2000) -> list[str]:
    words = text.split()
    chunks, current, count = [], [], 0
    for word in words:
        current.append(word)
        count += 1
        if count >= max_words:
            chunks.append(" ".join(current))
            current, count = [], 0
    if current:
        chunks.append(" ".join(current))
    return chunks   