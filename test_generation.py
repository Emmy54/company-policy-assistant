from app.retrieval import search_policies
from app.generation import generate_answer

question = "Can I keep a gift worth NGN 25,000 from a supplier?"

retrieved_sections = search_policies(question)

result = generate_answer(question, retrieved_sections)

print("\nGENERATED ANSWER:\n")
print(result)

print("\nANSWERED:", result["answered"])
print("CITATIONS:", len(result["citations"]))