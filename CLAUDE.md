# agent-gates

Quality gates for AI coding agents. Structural enforcement built in, semantic via LLMGate. ~150 lines of Python.

## Architecture

```
agent_gates/
  operator.py   — OperatorABC (universal interface) + GateOperator (enforcement)
  registry.py   — REGISTRY (name-based discovery)
  pipeline.py   — Pipeline (chain operators, gates block on failure)
  gates.py      — 5 structural gates + LLMGate for semantic evaluation
hooks/          — Shell scripts for Claude Code hook integration
examples/       — Example CLAUDE.md and settings.json for users
```

## Conventions

- All operators implement `run(storage, input_key, output_key)`
- Gates implement `check(storage) -> (bool, str)` and raise `GateError` on failure
- Storage is a shared dict — operators don't pass data directly
- Registry uses class names as keys: `@REGISTRY.register` → `REGISTRY.get("ClassName")`

## Self-enforcement

When working on this codebase, follow these gates yourself:

1. **Spec gate:** Before writing code, check that the task has a clear specification
2. **Diagnosis gate:** Before fixing bugs, write "Problem is X because Y" with evidence
3. **Test gate:** Before accepting a fix, verify tests cover the changed behavior
4. **QC gate:** After writing code, review against project conventions above
5. **Evidence gate:** Before committing, confirm the change works beyond "tests pass"

## Testing

```bash
uv run --python 3.12 pytest tests/ -v
```
