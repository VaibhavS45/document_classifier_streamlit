# main.py
from utils import extract_entities, extract_whitepaper_sections


# Lightweight keyword-based classifier to avoid heavy model dependencies
candidate_labels = [
    "research paper", "whitepaper", "technical report",
    "invoice", "receipt",
    "resume", "cv",
    "contract", "agreement",
    "business report", "blog post", "article"
]


def _normalize_label(label):
    l = label.lower()
    if "white" in l or "research" in l or "paper" in l:
        return "whitepaper"
    if "invoice" in l or "receipt" in l:
        return "invoice"
    if "resume" in l or "cv" in l:
        return "resume"
    if "contract" in l or "agreement" in l:
        return "contract"
    return "general"


def classify_document(text):
    sample = text[:2000].lower()
    scores = {}
    for label in candidate_labels:
        # simple keyword count: split label words
        score = 0
        for token in label.split():
            if token and token in sample:
                score += sample.count(token)
        scores[label] = score

    # pick best label
    best_label = max(scores, key=lambda k: scores[k])
    best_score = scores[best_label]

    if best_score == 0:
        return {"label": "general", "confidence": 0.35, "all_predictions": []}

    # simple confidence: normalize by length of sample
    confidence = min(0.99, best_score / max(1, len(sample.split()) / 30))

    normalized = _normalize_label(best_label)
    # prepare top predictions list
    top = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
    top_predictions = [(t[0], float(t[1])) for t in top]

    return {"label": normalized, "confidence": float(confidence), "all_predictions": top_predictions}


def structured_output(text, doc_type):
    entities = extract_entities(text, doc_type)

    if doc_type in ["whitepaper", "research paper", "technical report"]:
        sections = extract_whitepaper_sections(text)
        output = {
            "document_type": doc_type,
            "extracted_fields": {
                "title": text[:100] if len(text) > 100 else text,
                "authors": entities.get("PERSON", []),
                "organizations": entities.get("ORG", []),
                "publication_date": entities.get("DATE", []),
                "technologies": entities.get("TECH", []),
                "key_sections": {
                    "abstract": sections["abstract"][:500] + "..." if len(sections["abstract"]) > 500 else sections[
                        "abstract"],
                    "methodology": sections["methodology"][:500] + "..." if len(sections["methodology"]) > 500 else
                    sections["methodology"],
                    "key_findings": sections["results"][:500] + "..." if len(sections["results"]) > 500 else sections[
                        "results"]
                },
                "reference_count": len(sections["references"])
            }
        }
    elif doc_type == "invoice":
        output = {
            "document_type": "invoice",
            "extracted_fields": {
                "vendor_name": entities.get("ORG", []),
                "invoice_date": entities.get("DATE", []),
                "total_amount": entities.get("MONEY", []),
                "line_items": []
            }
        }
    elif doc_type == "resume":
        output = {
            "document_type": "resume",
            "extracted_fields": {
                "candidate_name": entities.get("PERSON", []),
                "contact_info": {
                    "email": entities.get("EMAIL", []),
                    "phone": entities.get("PHONE", [])
                },
                "skills": entities.get("TECH", []),
                "education": [],
                "work_experience": []
            }
        }
    elif doc_type == "contract":
        output = {
            "document_type": "contract",
            "extracted_fields": {
                "parties": entities.get("ORG", []),
                "dates": entities.get("DATE", []),
                "key_clauses": []
            }
        }
    else:
        output = {
            "document_type": doc_type,
            "extracted_fields": {
                "key_entities": {k: v for k, v in entities.items() if v},
                "summary": text[:300] + "..." if len(text) > 300 else text
            }
        }

    return output
