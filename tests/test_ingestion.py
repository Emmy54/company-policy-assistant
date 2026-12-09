from app.ingestion import load_policy_sections

def test_policy_sections_are_loaded_correctly():
    sections = load_policy_sections("policies")

    document_ids = {
        section["doc_id"] for section in sections
    }
    assert len(document_ids) == 10

def test_policy_sections_are_extracted():
    sections = load_policy_sections("policies")

    assert len(sections) == 48

def test_section_metadata_is_preserved():
    sections = load_policy_sections("policies")

    annual_leave = [
        section for section in sections 
        if section["doc_id"] == "01_annual_leave_policy"
        and section["section"] == "3"
    ]

    assert len(annual_leave) == 1
    assert annual_leave[0]["title"] == "Entitlement"
    assert annual_leave[0]["content"] != ""