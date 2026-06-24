"""API tests for the /documents endpoint — access matrix and lifecycle filtering."""
import json
import pytest
import requests
from pathlib import Path

BASE_URL = "https://main-knowledge-assistant.newpage.workers.dev"
DATA_DIR = Path(__file__).parent.parent / "data"

with open(DATA_DIR / "documents_matrix.json") as f:
    DOCUMENTS_MATRIX = json.load(f)


def _get_documents(region: str, role: str) -> list:
    resp = requests.get(
        f"{BASE_URL}/documents",
        headers={"X-User-Region": region, "X-User-Role": role},
    )
    assert resp.status_code == 200
    return resp.json()


@pytest.mark.parametrize(
    "case",
    DOCUMENTS_MATRIX,
    ids=[f"{c['region']}_{c['role']}" for c in DOCUMENTS_MATRIX],
)
class TestDocumentsEndpoint:
    """Verify documents endpoint filters by region, role, and lifecycle."""

    def test_expected_docs_present(self, case):
        """Docs matching user's access should be present."""
        docs = _get_documents(case["region"], case["role"])
        doc_ids = [d["doc_id"] for d in docs]
        for expected_id in case["expected_doc_ids"]:
            assert expected_id in doc_ids, (
                f"{expected_id} should be visible to {case['region']}/{case['role']}"
            )

    def test_forbidden_docs_absent(self, case):
        """Docs outside user's access must not appear."""
        docs = _get_documents(case["region"], case["role"])
        doc_ids = [d["doc_id"] for d in docs]
        for forbidden_id in case["forbidden_doc_ids"]:
            assert forbidden_id not in doc_ids, (
                f"{forbidden_id} should NOT be visible to {case['region']}/{case['role']}"
            )

    def test_no_non_approved_docs(self, case):
        """No Draft, In Review, or Retired documents should appear."""
        docs = _get_documents(case["region"], case["role"])
        for doc in docs:
            assert doc["state"] == "Approved", (
                f"Non-approved doc {doc['doc_id']} (state={doc['state']}) visible to "
                f"{case['region']}/{case['role']}"
            )
