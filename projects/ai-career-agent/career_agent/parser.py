from pathlib import Path
import re

def extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".pdf":
        import fitz
        doc = fitz.open(stream=data, filetype="pdf")
        return "\n".join(page.get_text() for page in doc)
    if suffix == ".docx":
        from docx import Document
        import io
        doc = Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    if suffix in {".txt", ".md"}:
        return data.decode("utf-8", errors="replace")
    raise ValueError("Supported CV formats: PDF, DOCX, TXT, MD.")

def infer_skills(text: str) -> list[str]:
    catalog = [
        "python", "machine learning", "deep learning", "natural language processing",
        "nlp", "generative ai", "llm", "large language models", "rag",
        "langchain", "agentic ai", "multi-agent systems", "pytorch", "tensorflow",
        "scikit-learn", "sql", "postgresql", "aws", "azure", "hugging face",
        "openai", "streamlit", "docker", "git", "power bi", "excel",
        "project management", "technical project management", "agile", "scrum",
        "data analysis", "computer vision", "transformers"
    ]
    normalized = text.lower()
    return [skill for skill in catalog if re.search(r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])", normalized)]
