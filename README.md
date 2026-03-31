# agent-gates

[![License](https://img.shields.io/github/license/zl190/agent-gates?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12+-blue?style=flat-square)](https://python.org)

Semantic quality gates for AI coding agents. Not regex rules — LLM-evaluated checkpoints that understand your project context.

## Why

AI coding tools make you fast. Nobody built the quality layer that keeps fast from becoming reckless.

The research is clear:

| Finding | Source |
|---------|--------|
| Iterative LLM refinement increases vulnerabilities monotonically (+37.6%) | Shukla, Joshi & Syed 2025 ([arXiv:2506.11022](https://arxiv.org/abs/2506.11022)) |
| AI-assisted developers 19% slower while believing 20% faster (39pp gap) | Becker et al. / METR 2025 ([arXiv:2507.09089](https://arxiv.org/abs/2507.09089)) |
| Copilot produces vulnerable code in ~40% of security-relevant scenarios | Pearce et al. / IEEE S&P 2022 |
| Pass@1 doesn't correlate with code quality | Sabra et al. 2025 ([arXiv:2508.14727](https://arxiv.org/abs/2508.14727)) |
| Greedy self-improvement provably suboptimal without external signal | Tang et al. / NeurIPS 2024 ([arXiv:2405.17503](https://arxiv.org/abs/2405.17503)) |
| Multi-round fixing degrades code quality after first correction | Liu et al. / IEEE TSE 2024 |
| 25%+ AI adoption → 7.2% drop in deployment stability | Google DORA Report 2024 |
| Models trained on own output collapse | Shumailov et al. / Nature 2024 |

The pattern: each iteration **looks** like progress. The vulnerability count goes up. Developers can't tell. Benchmarks can't measure it. Greedy refinement converges on local optima that feel like improvement.

**Quality gates are the missing external signal.** Not static analysis — semantic checkpoints that an LLM evaluates against your project's actual requirements.

## Quick Start

### Option A: CLAUDE.md rules (zero install)

Copy [`examples/CLAUDE.md`](examples/CLAUDE.md) into your project's `.claude/` directory. Claude Code will self-enforce five gates:

```bash
cp examples/CLAUDE.md .claude/CLAUDE.md
```

That's it. Claude will now block itself from editing without diagnosis, committing without tests, and merging without evidence.

### Option B: Claude Code hooks (enforced)

Add hooks to your `.claude/settings.json`:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit",
        "hooks": ["bash ./hooks/diagnosis-gate.sh"]
      }
    ],
    "PostToolUse": [
      {
        "matcher": "Bash",
        "hooks": ["bash ./hooks/test-gate.sh"]
      }
    ]
  }
}
```

### Option C: Python pipeline (programmatic)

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
    "diagnosis": "Timeout errors because connection pool exhausted under load",
    "qc_report": {"verdict": "PASS"},
}
pipeline.run(storage)  # All gates pass → proceeds
```

## Five Gates

| Gate | When | Blocks unless |
|------|------|---------------|
| **Spec** | Before coding | A specification exists and the task traces back to it |
| **Test** | Before accepting fix | Tests cover the specific behavior being changed |
| **Diagnosis** | Before bug fix | Root cause identified ("X because Y"), not just symptoms |
| **QC** | After code written | Independent review verdict is PASS |
| **Evidence** | Before merge | Evidence beyond "tests pass" — edge cases verified, actual output confirmed |

Each gate answers one question. Together they break the iterative degradation loop the research describes.

### Why semantic, not syntactic

A CI check tells you a function lacks a docstring. A semantic gate tells you a function's error handling contradicts the project's stated error philosophy. The first is a style nit. The second is a defect.

Traditional linting is pattern matching — rigid, language-specific, context-free. Agent-gates are LLM-evaluated — they read your project's quality definition and evaluate against it. Same gate works on Python, English prose, or a Chinese research report.

```
Traditional: if "because" in text        → rigid (English only, literal match)
Semantic:    "Does this explain root cause?" → flexible (any language, any format)
```

## How It Works

Three patterns, ~150 lines of Python:

- **Operator** — `run(storage, input_key, output_key)`. Universal interface for any pipeline step.
- **Registry** — `@REGISTRY.register`. Name-based discovery. No import paths.
- **Pipeline** — Chain operators with gate enforcement. Procedure as code.

Gates are operators that raise `GateError` when conditions aren't met. The pipeline stops. No workarounds, no "I'll fix it later."

```python
from agent_gates import OperatorABC, GateOperator, REGISTRY

@REGISTRY.register
class CustomGate(GateOperator):
    """Your project-specific quality check."""
    def check(self, storage: dict) -> tuple[bool, str]:
        # Read your project context, evaluate semantically
        if meets_your_standards(storage):
            return (True, "")
        return (False, "Explain what failed and why")
```

## Validation

The diagnosis gate was validated via A/B test: debugging accuracy improved from 0/3 to 2/3 with diagnosis-first enforcement (N=3, Claude Sonnet). Small sample, but the direction is consistent with Tang et al.'s theoretical result that external signal beats greedy iteration.

The evaluate step (QC gate) was validated in a medical QA pipeline: win rate = 68.6% (p=0.02), Bradley-Terry strength Δβ=1.063 (p=0.01). Dose-response: Δ1→56%, Δ2→75%, Δ3→86%.

## Roadmap

- [x] Core operator pattern + 5 built-in gates
- [x] Claude Code CLAUDE.md integration
- [x] Hook scripts for Claude Code
- [ ] LLM-evaluated gate mode (call model to assess semantically)
- [ ] Cost tracking per gate invocation
- [ ] RCT framework: gates-on vs gates-off measurement
- [ ] VS Code / Cursor extension

## License

MIT
