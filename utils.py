# utils.py - lightweight helpers (no heavy ML models)
import re
try:
    import PyPDF2
except Exception:
    PyPDF2 = None

try:
    import docx
except Exception:
    docx = None


# --------- Read documents ----------
def read_pdf(file):
    if PyPDF2 is None:
        return ""
    pdf_reader = PyPDF2.PdfReader(file)
    text = ""
    for page in pdf_reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    return text.strip()


def read_docx(file):
    if docx is None:
        return ""
    try:
        doc = docx.Document(file)
        text = " \n".join([para.text for para in doc.paragraphs])
        return text.strip()
    except Exception:
        return ""


def read_txt(file):
    data = file.read()
    if isinstance(data, bytes):
        return data.decode("utf-8", errors="ignore").strip()
    return str(data).strip()


# --------- Extract entities (regex + heuristics) ----------
def extract_entities(text, doc_type):
    entities = {
        "PERSON": [], "ORG": [], "DATE": [], "GPE": [],
        "EMAIL": [], "PHONE": [], "MONEY": [], "TECH": []
    }

    # Emails
    entities["EMAIL"] = re.findall(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", text)

    # Phones
    phone_patterns = [
        r'\+?\d[\d\s\-()]{7,}\d',
        r'\(\d{3}\)\s?\d{3}[\s-]\d{4}',
        r'\d{3}[\s-]\d{3}[\s-]\d{4}'
    ]
    phones = []
    for p in phone_patterns:
        phones.extend(re.findall(p, text))
    entities["PHONE"] = list(dict.fromkeys(phones))

    # Money amounts (simple)
    entities["MONEY"] = re.findall(r"\$\s?\d+[\d,]*(?:\.\d{2})?", text)

    # Dates (simple patterns)
    date_patterns = [r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b", r"\b\w+ \d{1,2}, \d{4}\b"]
    dates = []
    for p in date_patterns:
        dates.extend(re.findall(p, text))
    entities["DATE"] = list(dict.fromkeys(dates))

    # Organizations: look for lines with 'Company' or capitalized multi-word phrases
    orgs = re.findall(r"\b[A-Z][a-zA-Z0-9&\-]{2,}(?:\s+[A-Z][a-zA-Z0-9&\-]{2,}){0,3}\b", text)
    entities["ORG"] = list(dict.fromkeys([o for o in orgs if len(o) > 2]))

    # Persons: naive capitalized name sequences (2 words)
    persons = re.findall(r"\b[A-Z][a-z]+\s[A-Z][a-z]+\b", text)
    entities["PERSON"] = list(dict.fromkeys(persons))

    # Technical terms common in whitepapers
    tech_terms = [
        "LLM", "AI", "Machine Learning", "Deep Learning", "NLP",
        "Transformer", "GPT", "BERT", "Generative AI", "Neural Network"
    ]
    found_tech = []
    for term in tech_terms:
        if re.search(r"\b" + re.escape(term) + r"\b", text, re.IGNORECASE):
            found_tech.append(term)
    entities["TECH"] = found_tech

    # For invoices, try to capture amounts if not captured above
    if doc_type == "invoice" and not entities["MONEY"]:
        entities["MONEY"] = re.findall(r"\d+[\d,]*(?:\.\d{2})?\s?(?:USD|dollars)?", text)

    return entities


# --------- Simple context lookup for Q&A (no models) ----------
def rag_answer(question, document_text, k=3):
    if not document_text:
        return "No content to answer from."

    # Split into paragraphs as chunks
    chunks = [c.strip() for c in document_text.split('\n') if len(c.strip()) > 30]
    if not chunks:
        chunks = [document_text[i:i+300] for i in range(0, len(document_text), 300)]

    q_words = [w.lower() for w in re.findall(r"\w+", question) if len(w) > 2]
    if not q_words:
        return "Please ask a more specific question."

    scores = []
    for chunk in chunks:
        c_words = [w.lower() for w in re.findall(r"\w+", chunk)]
        overlap = sum(1 for w in q_words if w in c_words)
        scores.append(overlap)

    # pick top k chunks
    top_idx = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
    best_context = " ".join([chunks[i] for i in top_idx if scores[i] > 0])

    if not best_context:
        # fallback: return a short extractive summary (first 300 chars)
        return (document_text[:300] + "...") if len(document_text) > 300 else document_text

    # return the best context as the answer (simple extractive)
    return best_context[:800] + ("..." if len(best_context) > 800 else "")


# --------- Extract key sections from whitepapers ----------
def extract_whitepaper_sections(text):
    sections = {
        "abstract": "",
        "introduction": "",
        "methodology": "",
        "results": "",
        "conclusion": "",
        "references": []
    }

    lines = text.split('\n')
    current_section = None

    for line in lines:
        line_lower = line.lower().strip()

        if any(keyword in line_lower for keyword in ['abstract', 'summary']):
            current_section = 'abstract'
        elif 'introduction' in line_lower:
            current_section = 'introduction'
        elif any(keyword in line_lower for keyword in ['method', 'methodology', 'approach']):
            current_section = 'methodology'
        elif any(keyword in line_lower for keyword in ['result', 'finding', 'experiment']):
            current_section = 'results'
        elif any(keyword in line_lower for keyword in ['conclusion', 'discussion']):
            current_section = 'conclusion'
        elif any(keyword in line_lower for keyword in ['reference', 'bibliography']):
            current_section = 'references'
        elif current_section and line.strip():
            if current_section == 'references':
                if line.strip() not in sections['references']:
                    sections['references'].append(line.strip())
            else:
                sections[current_section] += line + " "

    return sections



