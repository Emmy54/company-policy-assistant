
import re
import unicodedata


def normalize_text(text):
    """Normalize harmless formatting differences in quotations."""
    text = unicodedata.normalize("NFKC", text)

    text = text.translate(str.maketrans({
        "\u2010": "-",
        "\u2011": "-",
        "\u2012": "-",
        "\u2013": "-",
        "\u2014": "-",
        "\u2212": "-",
    }))

    text = text.translate(str.maketrans({
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
    }))

    text = re.sub(r"[*_`]", "", text)

    return " ".join(text.split()).casefold()


def validate_citations(citations, retrieved_sections):
    validated_citations = []
    seen_citations = set()

    if not isinstance(citations, list):
        return validated_citations

    for citation in citations:
        if not isinstance(citation, dict):
            continue

        doc_id = citation.get("doc_id")
        section_number = citation.get("section")
        quote = citation.get("quote")

        if not isinstance(doc_id, str) or not isinstance(quote, str):
            continue

        if not isinstance(section_number, (str, int)):
            continue

        section_number = str(section_number)
        normalized_quote = normalize_text(quote)

        if not normalized_quote:
            continue

        citation_key = (doc_id, section_number, normalized_quote)

        if citation_key in seen_citations:
            continue

        for section in retrieved_sections:
            if (
                doc_id == section["doc_id"]
                and section_number == str(section["section"])
                and normalized_quote in normalize_text(section["content"])
            ):
                validated_citations.append(citation)
                seen_citations.add(citation_key)
                break

    return validated_citations
