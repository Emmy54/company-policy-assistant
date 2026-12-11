import os
import json
from app.validation import validate_citations
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

if not MODEL:
    raise ValueError("LLM_MODEL is not set in the environment variables.")

client = OpenAI(api_key=API_KEY, base_url="https://api.groq.com/openai/v1")


def generate_answer(question, retrieved_sections):
    policy_context = ""

    for section in retrieved_sections:
        policy_context += (
            f"\nDocument: {section['doc_id']}\n"
            f"Section: {section['section']}\n"
            f"Title: {section['title']}\n"
            f"Policy text:\n{section['content']}\n"
        )

    system_prompt = """
        You are a company policy assistant.

        Follow these rules strictly:
        1. Answer using ONLY the supplied policy text.
        2. Never invent or assume company policies.
        3. If the evidence does not answer the question,
        return a clear refusal.
        4. Every factual claim must be supported by policy evidence.
        5. Keep answers concise and easy to understand.
        6. Do not invent citations or quotations.
        7. Never invent prohibitions, permissions, or obligations.
        Only state what the policy explicitly establishes.

        8. When a decision is reserved for a department,
        clearly state that the department makes the decision.
        Do not make that decision on its behalf.
        9. Distinguish between permission, requirements,
        conditions, and decisions reserved for other departments.
        10. Every citation quote must be copied as one continuous,
        verbatim excerpt from the supplied policy section.
        Do not combine separate bullets or sentences while skipping
        intervening text. You may quote a shorter continuous excerpt.

        Return a JSON object with:
        - answered: boolean
        - answer: string
        - citations: array containing doc_id, section and quote.

        If the question cannot be answered:
        - answered must be false.
        - citations must be an empty array.
        - answer must be a short refusal message.

        Return JSON only. Do not include Markdown code fences.
        """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": (
                    f"Question: {question}\n\n"
                    f"Retrieved policy evidence:\n{policy_context}"
                ),
            },
        ],
        temperature=0,
    )

    raw_response = response.choices[0].message.content

    # Convert the JSON string into a Python dictionary.
    result = json.loads(raw_response)

    if not isinstance(result, dict):
        raise ValueError("The LLM response must be a JSON object.")

    answered = result.get("answered")
    answer = result.get("answer")
    citations = result.get("citations")

    # print("\nDEBUG: RAW LLM RESPONSE")


    # print(raw_response)

    # print("\nDEBUG: LLM CITATIONS")
    # print(citations)

    # print("\nDEBUG: RETRIEVED SECTIONS")

    for section in retrieved_sections:
        if (
            doc_id == section["doc_id"]
            and section_number == str(section["section"])
        ):
            normalized_content = normalize_text(section["content"])

            print("\n--- CITATION COMPARISON DEBUG ---")
            print("Document:", doc_id)
            print("Section:", section_number)
            print("Original quote:", repr(quote))
            print("Normalized quote:", repr(normalized_quote))
            print("Normalized content:", repr(normalized_content))
            print("Quote found:", normalized_quote in normalized_content)

            if normalized_quote in normalized_content:
                validated_citations.append(citation)
                seen_citations.add(citation_key)
                break
        raise ValueError("The LLM returned an invalid response structure.")

    # Handle questions the model cannot answer.
    if not answered:
        return {
            "question": question,
            "answered": False,
            "answer": answer,
            "citations": [],
        }

    # Verify every citation against the retrieved policy sections.
    valid_citations = validate_citations(citations, retrieved_sections)

    # print("\nDEBUG: VALIDATED CITATIONS")
    # print(valid_citations)
    # Reject the answer if any citation is invalid or missing.
    if not valid_citations:        
        return {
            "question": question,
            "answered": False,
            "answer": "I couldn't verify sufficient policy evidence to answer that question.",
            "citations": [],
        }

    return {
        "question": question,
        "answered": True,
        "answer": answer,
        "citations": valid_citations,
    }
