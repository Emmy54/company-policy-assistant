from pathlib import Path
import re

SECTION_PATTERN = re.compile(
     r"^##\s+(\d+)\.\s+(.+?)\s*$",
     re.MULTILINE
)

def load_policy_sections(policy_directory = "policies"):
    """
    Read Markdown policy files and split them into numbered sections
    """
    policy_paths = Path(policy_directory)

    if not policy_paths.exists():
        raise FileNotFoundError(f"Policy directory '{policy_directory}' does not exist.")

    sections = []

    policy_files = sorted(policy_paths.glob("*.md"))

    if not policy_files:
        raise FileNotFoundError(f"No Markdown files found in '{policy_directory}'.")   

    for file_path in policy_files:
        document_text = file_path.read_text(encoding="utf-8")

        headings = list(SECTION_PATTERN.finditer(document_text))

        for index, heading in enumerate(headings):
            section_number = heading.group(1)
            section_title = heading.group(2)


            content_start = heading.end()

            if index + 1 < len(headings):
                content_end = headings[index + 1].start()
            else:
                content_end = len(document_text)

            section_content = document_text[content_start:content_end].strip()
            sections.append({
                "doc_id": file_path.stem,
                "section": section_number,
                "title": section_title,
                "content": section_content
            })

    return sections

    
    
