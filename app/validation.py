import re

def normalize_text(text):
    """
    Normalize harmless Markdown and whitespace in the text to improve matching.
    """
    text = re.sub(r"[*_`]", "", text)  # Remove Markdown formatting
    return " ".join(text.split()).casefold()  # Normalize whitespace

def validate_citations(citations, retrieved_sections):
    validated_citations = []

    if not isinstance(citations, list):
        return validated_citations

    for citation in citations:
        if not isinstance(citation, dict):
            continue

        doc_id = citation.get("doc_id")
        section_number = citation.get("section")
        quote = citation.get("quote")

        if not all(isinstance(value, str) for value in [
            doc_id, section_number, quote
        ]):
            continue

        normalized_quote = normalize_text(quote)

        if not normalized_quote:
            continue

        # Check if the citation matches any retrieved section
        for section in retrieved_sections:
            if (
                doc_id == section["doc_id"] and
                section_number == str(section["section"]) and
                normalized_quote in normalize_text(section["content"])
            ):
                validated_citations.append(citation)
                break

    return validated_citations