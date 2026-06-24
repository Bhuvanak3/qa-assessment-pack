# Reflection

## Where AI/LLM evaluation tooling genuinely helps

For a system like this Knowledge Assistant, AI eval tools (Ragas, DeepEval, Promptfoo) are useful for:

- **Grounding checks** — automatically detecting whether an answer is actually supported by the cited document, rather than hallucinated. This is tedious to do manually across hundreds of question/answer pairs.
- **Regression detection at scale** — after a model swap or prompt change, running the full golden set and flagging answers that drifted beyond a threshold. You can't eyeball 100+ responses every deploy.
- **Semantic similarity scoring** — when exact string matching is too brittle, these tools can tell you whether two answers are "close enough" in meaning even if the wording changed.
- **Batch evaluation** — testing the full combinatorial matrix (3 regions × 4 roles × N questions) produces a lot of output. Eval tools help score and summarise results quickly.

## Where it falls short

- **Access control and lifecycle rules are binary** — a document either should or shouldn't surface. You don't need fuzzy semantic scoring for that; a simple assert works better and is more trustworthy.
- **Citation correctness is deterministic** — the citation is either D-002 or it isn't. LLM-based judges add noise here without adding value.
- **False confidence** — an LLM judge might rate a hallucinated answer as "grounded" if it sounds plausible. For safety-critical checks (role leakage, retired content surfacing), I trust hard-coded assertions over AI scoring.
- **Reproducibility** — LLM-based evaluators can themselves be non-deterministic, making test runs flaky for the wrong reasons.

## Which checks survive a model swap

**Would survive:**
- Refusal detection (checking for semantic refusal phrases, not exact wording)
- Citation ID checks (D-001, D-002 etc. are stable identifiers)
- `must_contain` / `must_not_contain` on factual values (e.g. "3 days", "JPY 8000") — these come from the source documents, not the model
- Access boundary checks (should a given role/region get an answer at all)
- `/documents` endpoint tests (purely API behaviour, no model involved)

**Would likely break:**
- Any check that depends on exact phrasing of the answer (which is why I avoided exact string matching)
- Refusal detection if the new model uses different refusal language (mitigated by checking multiple phrases)
- `must_contain` checks if the model paraphrases numbers differently (e.g. "three" vs "3") — though normalisation helps

## Keeping the suite maintainable with AI coding assistants

**Do's:**
- Use AI assistants to generate the boilerplate and parametrisation scaffolding — they're good at that
- Always review generated assertions manually — the AI doesn't know your product's access rules
- Keep test data in JSON files separate from test logic — easier to review, easier to extend
- Pin the golden dataset to ground truth from the product spec, not from what the system currently returns
- Run the suite after every AI-generated change to confirm it still catches known defects

**Don'ts:**
- Don't let the AI generate expected values by querying the system — that just locks in current (possibly buggy) behaviour
- Don't accept overly specific assertions the AI suggests (exact string matches on full answers)
- Don't skip understanding what each test does — if you can't explain why it fails, you can't trust it
- Don't generate tests without reading the spec first — the AI will guess at business rules and get them wrong
- Don't use AI to write the reflection section of a take-home assignment (ironic, I know)

## What I'd add with more time

- **Performance baseline tests** — response time P95 under normal load, to catch regressions after model or infra changes
- **Drift detection** — store answer snapshots and alert when answers shift beyond a cosine similarity threshold after deploys
- **More adversarial inputs** — role escalation via header manipulation, SQL/NoSQL injection in the question field, unicode edge cases
- **Automated eval scoring with Promptfoo** — for the grounding and hallucination checks that benefit from semantic scoring
- **CI pipeline integration** — GitHub Actions running API tests on every PR, UI tests nightly
- **Contract testing** — validate API responses against the OpenAPI spec schema automatically
- **Load testing** — verify the system behaves correctly under concurrent requests (access rules don't break under race conditions)
