# Quality Gates

This project enforces five quality gates. Follow them for every change.

## Gates

### 1. Spec Gate (before coding)
Before writing any code, confirm a specification exists for the task. If no spec:
- Ask what the expected behavior should be
- Write the spec before proceeding
- Never solve a problem that hasn't been defined

### 2. Diagnosis Gate (before bug fixes)
Before fixing any bug, write a diagnosis in this format:
```
Problem is [what] because [root cause]. Evidence: [how you know].
```
Do not edit code until the diagnosis is written. Fixing symptoms without understanding causes leads to iterative degradation.

### 3. Test Gate (before accepting fixes)
Before accepting a fix, verify:
- Tests exist that cover the specific behavior being changed
- Tests would catch a regression if the fix were reverted
- New attack surface introduced by the change is tested

### 4. QC Gate (after writing code)
After writing code, review against project conventions:
- Does error handling match the project's stated patterns?
- Does the change introduce architectural inconsistency?
- Would a different developer understand this without the PR description?

### 5. Evidence Gate (before merge)
Before committing, provide evidence beyond "tests pass":
- Show the specific output that confirms correctness
- Verify edge cases from the original bug report
- If the fix changes behavior, demonstrate both old and new behavior
