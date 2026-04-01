# agent-gates

[![License](https://img.shields.io/github/license/zl190/agent-gates?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12+-blue?style=flat-square)](https://python.org)

Quality gates for AI coding agents. Structural enforcement built in, semantic evaluation via LLM.

## Why

AI coding tools make you fast. Nobody built the quality layer that keeps fast from becoming reckless.

| Finding | Source |
|---------|--------|
| Iterative LLM refinement increases vulnerabilities monotonically | Shukla, Joshi & Syed 2025 ([arXiv:2506.11022](https://arxiv.org/abs/2506.11022)) |
| AI-assisted developers 19% slower while believing 20% faster | Becker et al. / METR 2025 ([arXiv:2507.09089](https://arxiv.org/abs/2507.09089)) |
| Copilot vulnerable in ~40% of security-relevant scenarios | Pearce et al. / IEEE S&P 2022 ([doi:10.1109/SP46215.2023.10179324](https://doi.org/10.1109/SP46215.2023.10179324)) |
| Pass@1 doesn't correlate with code quality | Sabra et al. 2025 ([arXiv:2508.14727](https://arxiv.org/abs/2508.14727)) |
| Greedy self-improvement provably suboptimal without external signal | Tang et al. / NeurIPS 2024 ([arXiv:2405.17503](https://arxiv.org/abs/2405.17503)) |
| Models trained on own output collapse | Shumailov et al. / Nature 2024 ([doi:10.1038/s41586-024-07566-y](https://doi.org/10.1038/s41586-024-07566-y)) |

**Quality gates are the missing external signal.**

## Quick Start

### Option A: CLAUDE.md rules (zero install)

Copy one file. Claude Code self-enforces five gates:

```bash
cp examples/CLAUDE.md .claude/CLAUDE.md
```

### Option B: Claude Code hooks (enforced)

```bash
cp -r hooks/ ./hooks/
# Add to .claude/settings.json — see examples/settings.json
```

### Option C: Python library

```bash
pip install agent-gates
```

```python
from agent_gates import Pipeline

pipeline = Pipeline([
    ("SpecGate",      "spec",       "_"),
    ("DiagnosisGate", "diagnosis",  "_"),
    ("QCGate",        "qc_report",  "_"),
])

storage = {
    "spec": "Add retry logic to API client",
    "diagnosis": "Timeout errors — connection pool exhausted under concurrent load",
    "qc_report": {"verdict": "PASS"},
}
pipeline.run(storage)  # All gates pass
```

## Five Gates

| Gate | When | Blocks unless |
|------|------|---------------|
| **Spec** | Before coding | A specification exists and the task traces back to it |
| **Test** | Before accepting fix | Tests cover the specific behavior being changed |
| **Diagnosis** | Before bug fix | Root cause identified with sufficient detail (min 20 chars) |
| **QC** | After code written | Independent review verdict is PASS |
| **Evidence** | Before merge | Evidence beyond "tests pass" — edge cases verified |

The built-in gates are **structural checks**: they verify presence, format, and minimum substance. They catch "you skipped a step" — not "your reasoning is wrong."

## Semantic evaluation with LLMGate

For checks that require understanding context, use `LLMGate` with your own evaluation function:

```python
from agent_gates import LLMGate

def eval_diagnosis(storage: dict) -> tuple[bool, str]:
    import anthropic
    client = anthropic.Anthropic()
    diagnosis = storage.get("diagnosis", "")
    resp = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=200,
        messages=[{"role": "user", "content":
            f"Does this diagnosis identify a root cause (not just symptoms)? "
            f"Answer PASS or FAIL with one sentence.\n\n{diagnosis}"
        }],
    )
    text = resp.content[0].text
    passed = text.strip().upper().startswith("PASS")
    return (passed, text)

gate = LLMGate(eval_fn=eval_diagnosis)
passed, reason = gate.check(storage)
```

This is where "semantic" becomes real. The LLM reads your project context — a semantic gate can tell you that a function's error handling contradicts the project's stated error philosophy. A linter can only tell you the function exists.

```
Structural (built-in):  "Does a diagnosis exist with >20 chars?"
Semantic (LLMGate):     "Does this diagnosis identify a root cause?"
```

Both are useful. Structural gates are free and fast. Semantic gates cost tokens but catch what structural gates can't.

## How It Works

Three patterns, ~150 lines of Python:

- **Operator** — `run(storage, input_key, output_key)`. Universal interface.
- **Registry** — `@REGISTRY.register`. Name-based discovery.
- **Pipeline** — Chain operators with gate enforcement. Gates raise `GateError` on failure.

```python
from agent_gates import GateOperator, REGISTRY

@REGISTRY.register
class CustomGate(GateOperator):
    def check(self, storage: dict) -> tuple[bool, str]:
        if meets_your_standards(storage):
            return (True, "")
        return (False, "What failed and why")
```

## Validation

Small samples, consistent direction:

- **Diagnosis gate** (A/B, Claude Sonnet, N=3): debugging accuracy 0/3 without → 2/3 with diagnosis-first enforcement. Consistent with Tang et al.'s theoretical result that external signal beats greedy iteration.
- **QC gate** (medical QA pipeline, not a coding context): win rate 68.6% (p=0.02), Bradley-Terry Δβ=1.063 (p=0.01). Dose-response: 1 gate → 56%, 2 → 75%, 3 → 86% win rate.

These are preliminary. The experiment we need: a controlled trial comparing gates-on vs gates-off on real codebases, measuring defect rate and velocity. If you run this on your codebase, [open an issue](https://github.com/zl190/agent-gates/issues) — we want the data.

## Roadmap

- [x] Structural gate operators (5 built-in)
- [x] LLMGate for semantic evaluation
- [x] Claude Code integration (CLAUDE.md rules + hooks)
- [ ] Cost tracking per gate invocation
- [ ] RCT framework: gates-on vs gates-off measurement
- [ ] VS Code / Cursor extension

## License

MIT
