"""Built-in gate operators for common enforcement patterns."""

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

    Validated: A/B test on Claude Sonnet, debugging accuracy 0/3 → 2/3 with diagnosis-first.
    """

    def check(self, storage: dict) -> tuple[bool, str]:
        diagnosis = storage.get("diagnosis")
        if diagnosis and "because" in str(diagnosis).lower():
            return (True, "")
        return (False, "Write diagnosis first: 'Problem is ___ because ___'")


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
