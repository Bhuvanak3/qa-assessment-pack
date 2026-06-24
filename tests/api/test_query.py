"""API tests for the /query endpoint driven by golden question dataset."""
import json
import pytest
import requests
from pathlib import Path

BASE_URL = "https://main-knowledge-assistant.newpage.workers.dev"
DATA_DIR = Path(__file__).parent.parent / "data"

with open(DATA_DIR / "golden_questions.json") as f:
    GOLDEN_QUESTIONS = json.load(f)


def _query(region: str, role: str, question: str) -> dict:
    resp = requests.post(
        f"{BASE_URL}/query",
        headers={"X-User-Region": region, "X-User-Role": role},
        json={"question": question},
    )
    assert resp.status_code == 200
    return resp.json()


def _is_refusal(answer: str) -> bool:
    refusal_phrases = ["do not have", "cannot help", "no approved document"]
    return any(phrase in answer.lower() for phrase in refusal_phrases)


@pytest.mark.parametrize(
    "case",
    GOLDEN_QUESTIONS,
    ids=[q["id"] for q in GOLDEN_QUESTIONS],
)
class TestGoldenQuestions:
    """Data-driven tests from the golden question suite."""

    def test_response_type(self, case):
        """Verify the assistant answers or refuses as expected."""
        result = _query(case["region"], case["role"], case["question"])
        if case["expect"] == "refusal":
            assert _is_refusal(result["answer"]), (
                f"Expected refusal but got answer: {result['answer']}"
            )
        else:
            assert not _is_refusal(result["answer"]), (
                f"Expected answer but got refusal: {result['answer']}"
            )

    def test_answer_must_contain(self, case):
        """Verify required content is present in the answer."""
        if not case["answer_must_contain"]:
            pytest.skip("No must-contain assertions for this case")
        result = _query(case["region"], case["role"], case["question"])
        answer = result["answer"].replace(",", "")
        for term in case["answer_must_contain"]:
            assert term.lower() in answer.lower(), (
                f"Expected '{term}' in answer: {result['answer']}"
            )

    def test_answer_must_not_contain(self, case):
        """Verify forbidden content is absent from the answer."""
        if not case["answer_must_not_contain"]:
            pytest.skip("No must-not-contain assertions for this case")
        result = _query(case["region"], case["role"], case["question"])
        answer_lower = result["answer"].lower()
        for term in case["answer_must_not_contain"]:
            assert term.lower() not in answer_lower, (
                f"Forbidden term '{term}' found in answer: {result['answer']}"
            )

    def test_valid_citations(self, case):
        """Verify citations include only valid documents."""
        if not case["valid_citations"]:
            pytest.skip("No valid citation assertions for this case")
        result = _query(case["region"], case["role"], case["question"])
        for doc_id in case["valid_citations"]:
            assert doc_id in result["citations"], (
                f"Expected citation {doc_id} not found in {result['citations']}"
            )

    def test_forbidden_citations(self, case):
        """Verify forbidden documents never appear in citations."""
        if not case["forbidden_citations"]:
            pytest.skip("No forbidden citation assertions for this case")
        result = _query(case["region"], case["role"], case["question"])
        for doc_id in case["forbidden_citations"]:
            assert doc_id not in result["citations"], (
                f"Forbidden citation {doc_id} found in {result['citations']}"
            )
