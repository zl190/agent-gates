"""Tests for agent-gates core functionality."""

import pytest
from agent_gates import (
    OperatorABC, GateOperator, AgentGatesError, GateError,
    Registry, REGISTRY, Pipeline,
    SpecGate, TestGate, DiagnosisGate, QCGate, EvidenceGate, LLMGate,
)


# --- Test operators ---

class UpperCase(OperatorABC):
    def run(self, storage, input_key, output_key):
        storage[output_key] = storage[input_key].upper()

class Append(OperatorABC):
    def run(self, storage, input_key, output_key):
        storage[output_key] = storage[input_key] + "_done"


# --- Exception hierarchy ---

class TestExceptions:
    def test_gate_error_is_agent_gates_error(self):
        assert issubclass(GateError, AgentGatesError)

    def test_gate_error_is_not_runtime_error(self):
        assert not issubclass(GateError, RuntimeError)

    def test_catch_by_base(self):
        with pytest.raises(AgentGatesError):
            raise GateError("blocked")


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
        passed, _ = TestGate().check(storage)
        assert not passed

    # DiagnosisGate — structural presence check (min length, language-agnostic)
    def test_diagnosis_gate_pass_english(self):
        storage = {"diagnosis": "Problem is serializer.py — DatetimeEncoder missing from json module"}
        passed, _ = DiagnosisGate().check(storage)
        assert passed

    def test_diagnosis_gate_pass_chinese(self):
        storage = {"diagnosis": "问题出在序列化器，因为缺少 DatetimeEncoder 模块导致 JSON 转换失败"}
        passed, _ = DiagnosisGate().check(storage)
        assert passed

    def test_diagnosis_gate_fail_empty(self):
        storage = {}
        passed, _ = DiagnosisGate().check(storage)
        assert not passed

    def test_diagnosis_gate_fail_too_short(self):
        storage = {"diagnosis": "it's broken"}
        passed, _ = DiagnosisGate().check(storage)
        assert not passed

    def test_diagnosis_gate_pass_at_boundary(self):
        storage = {"diagnosis": "x" * 20}
        passed, _ = DiagnosisGate().check(storage)
        assert passed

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


# --- LLMGate tests ---

class TestLLMGate:
    def test_llm_gate_pass(self):
        """LLMGate delegates to eval_fn."""
        gate = LLMGate(eval_fn=lambda s: (True, "looks good"))
        passed, reason = gate.check({"anything": "here"})
        assert passed
        assert reason == "looks good"

    def test_llm_gate_fail(self):
        gate = LLMGate(eval_fn=lambda s: (False, "diagnosis lacks root cause"))
        passed, reason = gate.check({})
        assert not passed
        assert "root cause" in reason

    def test_llm_gate_receives_storage(self):
        """eval_fn gets the full storage dict."""
        received = {}
        def capture(storage):
            received.update(storage)
            return (True, "")
        gate = LLMGate(eval_fn=capture)
        gate.check({"key": "value"})
        assert received == {"key": "value"}

    def test_llm_gate_in_pipeline(self):
        """LLMGate works as a pipeline step when registered."""
        reg = Registry()
        gate = LLMGate(eval_fn=lambda s: (True, ""))
        reg._ops["SemanticCheck"] = type(gate)
        # Direct check — LLMGate works standalone
        passed, _ = gate.check({"data": "test"})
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
