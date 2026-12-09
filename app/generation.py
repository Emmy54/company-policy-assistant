import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")

if not API_KEY:
    raise ValueError("GROQ_API_KEY is not set in the environment variables.")

if not MODEL:
    raise ValueError("LLM_MODEL is not set in the environment variables.")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.groq.com/openai/v1"
)

def generate_answer(question, retrieved_sections):
    policy_context = ""

    for section in retrieved_sections:
        policy_context += (
            f"\nDocument ID: {section['doc_id']}\n"
            f"Section: {section['section']}\n"
            f"Title: {section['title']}\n"
            f"Policy Text: \n{section['content']}\n"
        )

    system_prompt = """You are a company policy assistant.

    Follow these rules strictly:
    1. Answer using ONLY the supplied policy text.
    2. Never invent or assume company policies.
    3. If the evidence does not answer the question,
       return a clear refusal.
    4. Every factual claim must be supported by policy evidence.
    5. Keep answers concise and easy to understand.
    6. Do not invent citations or quotations.
    7. Never imply that an action is permitted unless the
   policy explicitly grants that permission.

    8. Distinguish between permission, requirements,
   conditions, and decisions reserved for management
   or another department.

    Return your response as a JSON object with these fields:
    - answered: boolean
    - answer: string
    - citations: array of objects containing doc_id, section and quote.

    If the question cannot be answered:
    - answered must be false.
    - citations must be an empty array.
    - answer must be a short refusal message."""

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", 
             "content": (
                 f"Question: {question}\n\n"
                 f"Policy Context: {policy_context}"
             )}
        ],
        temperature=0.1
    )

    return response.choices[0].message.content