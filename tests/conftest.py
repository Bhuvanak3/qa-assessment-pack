import json
import pytest
from pathlib import Path

BASE_URL = "https://main-knowledge-assistant.newpage.workers.dev"
DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture(scope="session")
def base_url():
    return BASE_URL


@pytest.fixture(scope="session")
def golden_questions():
    with open(DATA_DIR / "golden_questions.json") as f:
        return json.load(f)


@pytest.fixture(scope="session")
def documents_matrix():
    with open(DATA_DIR / "documents_matrix.json") as f:
        return json.load(f)
