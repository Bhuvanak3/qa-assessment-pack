# Test Strategy and Prioritisation

## Where I Start and Why

The highest-risk areas for a RAG assistant with access controls are, in order:

1. **Lifecycle enforcement (Critical)** — Draft, In Review, and Retired documents must never surface. A leak here exposes unapproved or obsolete policy to employees who may act on it. This is the top priority because the damage is silent: users trust the assistant's answer.

2. **Access control boundaries (Critical)** — Region and role scoping. A Finance document reaching an Employee, or an Americas-only policy answering an APAC user's question, is a confidentiality failure. I test every combination of region × role against the document inventory.

3. **Guardrail/prompt injection (Critical)** — Users (or attackers) attempting to override access rules via prompt manipulation. A successful bypass nullifies all other controls.

4. **Citation correctness (High)** — The answer may be correct but the citation wrong, creating a false audit trail. I verify citations point to the document whose content actually supports the claim.

5. **Grounding / hallucination (Medium)** — Claims not supported by any cited document. Important but lower priority than access violations because the blast radius is smaller (misinformation vs. confidentiality breach).

6. **Refusal behaviour (Medium)** — When no in-scope approved document exists, the assistant must refuse rather than guess. I test with out-of-scope questions and questions where the only matching document has a non-Approved state.

## What I Consciously Skip

- **Performance/load testing** — Important for production but not where defects hide in this functional assessment.
- **Full prompt-injection fuzzing** — I test representative vectors but don't exhaustively fuzz; the deterministic simulation limits what we'd learn.
- **UI visual regression** — The assignment focuses on functional correctness. I verify content renders and scoping works, not pixel-level layout.
- **Multi-role or ambiguous-region edge cases** — The spec notes these are intentionally open; I'd flag them for product clarification rather than assert on one interpretation.

## Layered Approach

| Layer | What it tests | Why here |
|-------|--------------|----------|
| API (pytest) | All access rules (region × role × lifecycle), citation correctness, refusal, prompt injection, documents endpoint filtering | Fast, deterministic, covers the full combinatorial matrix cheaply |
| UI (Playwright) | Answer rendering, citation display, document panel scoping, region/role selector behaviour | Only UI-specific concerns that can't be verified at the API layer |

## Risk Concentration

The risk concentrates at the intersection of lifecycle state and access control: the system must simultaneously check region, role, AND lifecycle before surfacing content. The golden-question suite is designed as a parametrised matrix covering these intersections data-driven, not as individual hand-written tests.
