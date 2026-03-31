"""Tests for agent-gates core functionality."""

import pytest
from agent_gates import (
    OperatorABC, GateOperator, GateError, Registry, REGISTRY, Pipeline,
    SpecGate, TestGate, DiagnosisGate, QCGate, EvidenceGate,
)


# --- Test operators ---

class UpperCase(OperatorABC):
    def run(self, storage, input_key, output_key):
        storage[output_key] = storage[input_key].upper()

class Append(OperatorABC):
    def run(self, storage, input_key, output_key):
        storage[output_key] = storage[input_key] + "_done"


# --- Registry tests ---

class TestRegistry:
    def test_register_and_get(self):
        r = Registry()
        r.register(UpperCase)
        assert r.get("UpperCase") is UpperCase

    def test_decorator_style(self):
        r = Registry()

        @r.register
        class MyOp(OperatorABC):
            def run(self, storage, input_key, output_key):
                pass

        assert r.get("MyOp") is MyOp

    def test_missing_raises(self):
        r = Registry()
        with pytest.raises(KeyError, match="NoSuchOp"):
            r.get("NoSuchOp")

    def test_list(self):
        r = Registry()
        r.register(UpperCase)
        r.register(Append)
        assert set(r.list()) == {"UpperCase", "Append"}


# --- Operator tests ---

class TestOperator:
    def test_basic_operator(self):
        storage = {"text": "hello"}
        UpperCase().run(storage, "text", "result")
        assert storage["result"] == "HELLO"

    def test_chaining(self):
        storage = {"text": "hello"}
        UpperCase().run(storage, "text", "upper")
        Append().run(storage, "upper", "final")
        assert storage["final"] == "HELLO_done"


# --- Pipeline tests ---

class TestPipeline:
    def setup_method(self):
        self.reg = Registry()
        self.reg.register(UpperCase)
        self.reg.register(Append)

    def test_pipeline_runs(self, monkeypatch):
        monkeypatch.setattr("agent_gates.pipeline.REGISTRY", self.reg)
        p = Pipeline([
            ("UpperCase", "text", "upper"),
            ("Append", "upper", "final"),
        ])
        result = p.run({"text": "hello"})
        assert result["final"] == "HELLO_done"

    def test_dry_run(self, monkeypatch):
        monkeypatch.setattr("agent_gates.pipeline.REGISTRY", self.reg)
        p = Pipeline([("UpperCase", "x", "y"), ("Append", "y", "z")])
        assert p.dry_run() == ["UpperCase", "Append"]

    def test_dry_run_missing(self, monkeypatch):
        monkeypatch.setattr("agent_gates.pipeline.REGISTRY", self.reg)
        p = Pipeline([("UpperCase", "x", "y"), ("Ghost", "y", "z")])
        with pytest.raises(KeyError, match="Ghost"):
            p.dry_run()


# --- Gate tests ---

class TestGates:
    def test_spec_gate_pass(self):
        storage = {"spec": "feature: user login"}
        passed, _ = SpecGate().check(storage)
        assert passed

    def test_spec_gate_fail(self):
        storage = {}
        passed, reason = SpecGate().check(storage)
        assert not passed
        assert "spec" in reason.lower()

    def test_test_gate_pass(self):
        storage = {"test_results": {"passed": True}}
        passed, _ = TestGate().check(storage)
        assert passed

    def test_test_gate_fail(self):
        storage = {"test_results": {"passed": False, "reason": "2 failures"}}
        passed, reason = TestGate().check(storage)
        assert not passed

    def test_diagnosis_gate_pass(self):
        storage = {"diagnosis": "Problem is serializer.py because DatetimeEncoder missing"}
        passed, _ = DiagnosisGate().check(storage)
        assert passed

    def test_diagnosis_gate_fail_empty(self):
        storage = {}
        passed, _ = DiagnosisGate().check(storage)
        assert not passed

    def test_diagnosis_gate_fail_no_because(self):
        storage = {"diagnosis": "something is wrong"}
        passed, _ = DiagnosisGate().check(storage)
        assert not passed

    def test_qc_gate_pass(self):
        storage = {"qc_report": {"verdict": "PASS"}}
        passed, _ = QCGate().check(storage)
        assert passed

    def test_qc_gate_publish(self):
        storage = {"qc_report": {"verdict": "PUBLISH"}}
        passed, _ = QCGate().check(storage)
        assert passed

    def test_qc_gate_fail(self):
        storage = {"qc_report": {"verdict": "REVISE"}}
        passed, reason = QCGate().check(storage)
        assert not passed
        assert "REVISE" in reason

    def test_evidence_gate_pass(self):
        storage = {"claims": [
            {"text": "context degrades", "reference": "Liu et al. 2023"},
            {"text": "SM helps debugging", "evidence": "A/B test N=3"},
        ]}
        passed, _ = EvidenceGate().check(storage)
        assert passed

    def test_evidence_gate_fail(self):
        storage = {"claims": [
            {"text": "this is obviously true"},
        ]}
        passed, reason = EvidenceGate().check(storage)
        assert not passed
        assert "obviously true" in reason

    def test_evidence_gate_empty_claims(self):
        storage = {"claims": []}
        passed, _ = EvidenceGate().check(storage)
        assert passed


# --- Integration: pipeline with gates ---

class TestPipelineWithGates:
    def test_gate_blocks_pipeline(self):
        """Pipeline stops at gate if condition not met."""
        p = Pipeline([
            ("SpecGate", "spec", "_"),
            ("QCGate", "qc_report", "_"),
        ])
        storage = {}
        with pytest.raises(GateError, match="spec"):
            p.run(storage)

    def test_gate_passes_pipeline(self):
        """Pipeline proceeds when all gates pass."""
        p = Pipeline([
            ("SpecGate", "spec", "_"),
            ("QCGate", "qc_report", "_"),
        ])
        storage = {
            "spec": "feature spec here",
            "qc_report": {"verdict": "PASS"},
        }
        result = p.run(storage)
        assert result is storage
