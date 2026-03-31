"""Chain operators via shared storage. Gate operators enforce procedure."""

from .registry import REGISTRY
from .operator import GateError


class Pipeline:
    """Operator chain with shared storage bus.

    Steps are (operator_name, input_key, output_key) tuples.
    Operators read/write to shared storage dict — stateless, composable, restartable.
    """

    def __init__(self, steps: list[tuple[str, str, str]]) -> None:
        self.steps = steps

    def run(self, storage: dict) -> dict:
        """Execute all steps sequentially. Gates block on failure."""
        for i, (op_name, in_key, out_key) in enumerate(self.steps):
            op_cls = REGISTRY.get(op_name)
            try:
                op_cls().run(storage, in_key, out_key)
            except GateError as e:
                raise GateError(f"Step {i} ({op_name}): {e}") from e
        return storage

    def dry_run(self) -> list[str]:
        """Validate all operators exist without executing."""
        missing = []
        for op_name, _, _ in self.steps:
            try:
                REGISTRY.get(op_name)
            except KeyError:
                missing.append(op_name)
        if missing:
            raise KeyError(f"Missing operators: {missing}")
        return [op_name for op_name, _, _ in self.steps]
