---
paths:
  - "tests/**/*.py"
  - "agents/**/*.py"
  - "core/**/*.py"
---

### Testing Requirements

**Unit Test Coverage:**
Create Pytest tests for all new functions and classes in `tests/` directory (mirror source structure).

**Required Test Cases (minimum per function):**
1. Expected use case - Happy path with typical inputs
2. Edge case - Boundary conditions (empty input, null, max values, zero)
3. Failure case - Invalid inputs that should raise exceptions

**Example Test Structure:**
```python
# tests/unit/agents/test_vision_tools.py
def test_extract_layout_success():
    """Test layout extraction with valid screenshot."""
    pass

def test_extract_layout_empty_image():
    """Test layout extraction with empty/corrupted image."""
    pass

def test_extract_layout_invalid_format():
    """Test layout extraction raises error for invalid format."""
    pass
```

**Agent Tool Testing:**
Test agent tool functions individually before integration testing. Each function in `agents/*/tools.py` must have corresponding tests.

**Test Maintenance:**
After modifying any logic, check if existing tests need updates. Update tests in the same commit as code changes.

**Coverage Target:**
Aim for >80% code coverage on agent tools and core utilities. Use `pytest --cov` to measure.
