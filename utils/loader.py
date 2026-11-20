import PyPDF2
import io
import urllib.request
from html.parser import HTMLParser

class HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.text_parts = []
        self.in_ignored_tag = 0

    def handle_starttag(self, tag, attrs):
        if tag in ["script", "style", "head", "noscript"]:
            self.in_ignored_tag += 1
        else:
            self.text_parts.append(" ")

    def handle_endtag(self, tag):
        if tag in ["script", "style", "head", "noscript"]:
            self.in_ignored_tag = max(0, self.in_ignored_tag - 1)
        else:
            self.text_parts.append(" ")

    def handle_data(self, data):
        if self.in_ignored_tag == 0:
            self.text_parts.append(data)

    def get_text(self):
        full_text = "".join(self.text_parts)
        cleaned_lines = []
        for line in full_text.splitlines():
            cleaned_line = " ".join(line.split())
            if cleaned_line:
                cleaned_lines.append(cleaned_line)
        return "\n".join(cleaned_lines)


def load_pdf(uploaded_file):
    reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def load_text(uploaded_file):
    return uploaded_file.read().decode("utf-8")


def load_url(url):
    req = urllib.request.Request(
        url,
        headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    )
    with urllib.request.urlopen(req, timeout=15) as response:
        charset = response.headers.get_content_charset() or 'utf-8'
        html_content = response.read().decode(charset, errors='replace')
        
    parser = HTMLTextExtractor()
    parser.feed(html_content)
    return parser.get_text()


def chunk_text(text, chunk_size=300, overlap=50):

    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks