from app.retrieval import build_policy_index, search_policies

def test_search_returns_results():
    results = search_policies(
        "How many days of annual leave do employees get per year?"
    )
    first_result = results[0]

    assert "doc_id" in first_result
    assert "section" in first_result
    assert "title" in first_result
    assert "content" in first_result
    assert "distance" in first_result

def test_search_rejects_empty_question():
    import pytest

    with pytest.raises(ValueError):
        search_policies("")