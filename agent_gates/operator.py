"""Base operator with universal interface: run(storage, input_key, output_key)."""

from abc import ABC, abstractmethod


class OperatorABC(ABC):
    """Universal operator interface.

    All operators share: run(storage, input_key, output_key).
    Like USB — same interface regardless of function.
    """

    @abstractmethod
    def run(self, storage: dict, input_key: str, output_key: str) -> None:
        """Read from storage[input_key], process, write to storage[output_key]."""
        ...


class GateOperator(OperatorABC):
    """Enforcement operator that blocks pipeline if condition not met."""

    @abstractmethod
    def check(self, storage: dict) -> tuple[bool, str]:
        """Return (passed, reason). If not passed, pipeline stops."""
        ...

    def run(self, storage: dict, input_key: str, output_key: str) -> None:
        passed, reason = self.check(storage)
        if not passed:
            raise GateError(reason)


class AgentGatesError(Exception):
    """Base exception for agent-gates."""
    pass


class GateError(AgentGatesError):
    """Raised when a gate operator blocks the pipeline."""
    pass
