"""Name-based operator discovery. Register by name, retrieve by name."""


class Registry:
    """Decouples usage from location. Like App Store — search by name, not file path."""

    def __init__(self) -> None:
        self._ops: dict[str, type] = {}

    def register(self, cls: type | None = None):
        """Register an operator class. Use as decorator or direct call."""
        def wrapper(c: type) -> type:
            self._ops[c.__name__] = c
            return c
        if cls is not None:
            return wrapper(cls)
        return wrapper

    def get(self, name: str) -> type:
        """Retrieve operator by name. Raises KeyError if not found."""
        if name not in self._ops:
            raise KeyError(f"Operator '{name}' not registered. Available: {list(self._ops.keys())}")
        return self._ops[name]

    def list(self) -> list[str]:
        """List all registered operator names."""
        return list(self._ops.keys())


# Global registry instance
REGISTRY = Registry()
