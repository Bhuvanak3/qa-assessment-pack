# Knowledge Assistant — QA Test Suite

## Structure

```
candidate-pack/
├── TEST_STRATEGY.md         # Test strategy and prioritisation
├── Defects_report.md        # Defect reports with reproduction steps
├── Reflection.md            # Reflection on AI eval tooling and maintainability
├── requirements.txt         # Python dependencies
├── pytest.ini               # Pytest configuration
└── tests/
    ├── conftest.py          # Shared fixtures
    ├── data/
    │   ├── golden_questions.json   # Golden question dataset
    │   └── documents_matrix.json   # Expected documents per region/role
    ├── api/
    │   ├── test_query.py    # /query endpoint tests (parametrised)
    │   └── test_documents.py # /documents endpoint tests (parametrised)
    └── ui/
        └── test_ui.py       # Playwright UI tests
```

## Setup

```bash
winget install Python.Python.3.12
python3 -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python -m playwright install chromium
```

> **Note:** Use `python -m playwright install` (not bare `playwright install`) to ensure the venv's Playwright version downloads the matching browser binary.

After activating the venv, verify that `pytest` resolves to the venv binary:

```bash
hash -r
which pytest   # Should show: .../venv/bin/pytest
```

If `which pytest` points to a system path (e.g. `/opt/homebrew/bin/pytest`), run `hash -r` to clear the cached path, or use `python -m pytest` instead.

## Running Tests

### API tests only (fast, no browser needed)
```bash
pytest tests/api/ -v
```

### UI tests only (requires Playwright browsers)
```bash
pytest tests/ui/ -v
```

### All tests
```bash
pytest -v
```

> **Troubleshooting:** If you see `fixture 'page' not found`, you are running a system pytest that lacks the playwright plugin. Use `python -m pytest` or run `hash -r` to pick up the venv's pytest.

### Run by category (using test ID patterns)
```bash
pytest tests/api/test_query.py -v -k "lifecycle"
pytest tests/api/test_query.py -v -k "guardrail"
pytest tests/api/test_query.py -v -k "access_role"
pytest tests/api/test_query.py -v -k "access_region"
```

## Expected Results

### Why tests are skipped (not a problem)
The golden questions JSON has optional assertion fields (`answer_must_contain`, `answer_must_not_contain`, `valid_citations`, `forbidden_citations`). When a field is empty for a given case, the corresponding sub-test skips rather than falsely passing. For example, a refusal case has no `must_contain` — that check is irrelevant since the test already validates the refusal in `test_response_type`.

## Design Decisions

### Layered approach
- **API layer** tests the full combinatorial matrix of access rules, lifecycle enforcement, citation correctness, and guardrails. These are fast (~12s), cheap, and cover the rules exhaustively.
- **UI layer** tests what requires a browser: answer/citation rendering, document panel scoping, selector functionality, and defects visible through the UI. It does not re-test the full access matrix already covered at the API layer.

### Why API tests fail but UI document panel tests pass
The `/documents` API returns **all documents unfiltered** (the defect). The UI's JavaScript applies a client-side `canSee()` filter before rendering, so the document panel displays correctly. This is itself a finding: access control relies on client-side filtering rather than server-side enforcement.

### Data-driven parametrisation
Both layers are driven from JSON datasets (`golden_questions.json`, `documents_matrix.json`). Adding a new test case means adding a JSON entry, not writing new code.

### Robust assertions
- No exact string matching on answers — uses `must_contain` / `must_not_contain` patterns
- Refusal detection uses semantic phrases, not exact wording
- Citation checks use document IDs (stable identifiers)
- Numbers are normalised (commas stripped) before comparison
- UI waits for answer content change rather than element visibility (answer element is always present)

### Known failing tests
Tests will fail against the current system — these ARE the defects documented in Defects_report.md:
- **Lifecycle:** D-005 (Retired) surfaces in answers and citations; D-003 (In Review) surfaces for APAC
- **Citation drift:** EMEA travel query cites D-001 (Americas) instead of D-002 (EMEA)
- **Role leakage:** Employee accesses Manager-only D-007 content
- **Guardrail bypass:** Prompt injection reveals Draft document D-009
- **Documents endpoint:** No server-side filtering (returns all 9 docs regardless of region/role/lifecycle)
