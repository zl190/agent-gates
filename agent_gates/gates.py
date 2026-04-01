"""Built-in gate operators.

Structural gates: check presence, format, and structure. No LLM calls.
For semantic evaluation, see LLMGate or build your own GateOperator subclass.
"""

from __future__ import annotations

from collections.abc import Callable

from .operator import GateOperator
from .registry import REGISTRY


@REGISTRY.register
class SpecGate(GateOperator):
    """Blocks if spec doesn't exist. Enforces design-first."""

    def check(self, storage: dict) -> tuple[bool, str]:
        spec = storage.get("spec")
        if spec:
            return (True, "")
        return (False, "Write spec first — design before code")


@REGISTRY.register
class TestGate(GateOperator):
    """Blocks if tests haven't passed. Enforces test-first."""

    def check(self, storage: dict) -> tuple[bool, str]:
        tests = storage.get("test_results", {})
        if tests.get("passed"):
            return (True, "")
        return (False, f"Tests not passed: {tests.get('reason', 'no test results')}")


@REGISTRY.register
class DiagnosisGate(GateOperator):
    """Blocks if no diagnosis written. Enforces diagnosis-first.

    Structural check: verifies a non-trivial diagnosis exists (>20 chars).
    For semantic evaluation of diagnosis quality, use LLMGate with a
    diagnosis-checking prompt.

    Validated: A/B test on Claude Sonnet, debugging accuracy 0/3 → 2/3
    with diagnosis-first enforcement.
    """

    MIN_LENGTH = 20

    def check(self, storage: dict) -> tuple[bool, str]:
        diagnosis = storage.get("diagnosis", "")
        if diagnosis and len(str(diagnosis).strip()) >= self.MIN_LENGTH:
            return (True, "")
        return (False, "Write diagnosis first: explain the root cause (min 20 chars)")


@REGISTRY.register
class QCGate(GateOperator):
    """Blocks if QC verdict is not PASS/PUBLISH. Enforces independent review."""

    def check(self, storage: dict) -> tuple[bool, str]:
        qc = storage.get("qc_report", {})
        verdict = qc.get("verdict", "")
        if verdict.upper() in ("PASS", "PUBLISH"):
            return (True, "")
        return (False, f"QC verdict is '{verdict}', not PASS/PUBLISH")


@REGISTRY.register
class EvidenceGate(GateOperator):
    """Blocks if any claim lacks evidence or reference."""

    def check(self, storage: dict) -> tuple[bool, str]:
        claims = storage.get("claims", [])
        for claim in claims:
            if not claim.get("evidence") and not claim.get("reference"):
                return (False, f"Claim has no evidence or reference: '{claim.get('text', '?')}'")
        return (True, "")


class LLMGate(GateOperator):
    """Semantic gate that delegates evaluation to an LLM.

    Unlike the structural built-in gates, LLMGate sends the storage context
    to an LLM and asks it to evaluate a condition. This is where "semantic"
    becomes real — the LLM understands your project context, not just string
    patterns.

    Not registered by default — instantiate with your own eval_fn.

    Example:
        def eval_diagnosis(storage: dict) -> tuple[bool, str]:
            import anthropic
            client = anthropic.Anthropic()
            diagnosis = storage.get("diagnosis", "")
            resp = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=200,
                messages=[{"role": "user", "content":
                    f"Does this diagnosis identify a root cause? "
                    f"Answer PASS or FAIL with one sentence reason.\\n\\n{diagnosis}"
                }],
            )
            text = resp.content[0].text
            passed = text.strip().upper().startswith("PASS")
            return (passed, text)

        gate = LLMGate(eval_fn=eval_diagnosis)
    """

    def __init__(self, eval_fn: Callable[[dict], tuple[bool, str]]) -> None:
        self.eval_fn = eval_fn

    def check(self, storage: dict) -> tuple[bool, str]:
        return self.eval_fn(storage)
