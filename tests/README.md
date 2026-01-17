# Testing Strategy

## Test Execution Policy (Phase 1.2)

**Per Agent Development:** 1 unit test + 1 integration test

### Running Tests

```bash
# Run all tests (stops after 2 failures)
pytest

# Run only unit tests
pytest -m unit

# Run only integration tests
pytest -m integration

# Run tests for specific agent
pytest tests/unit/test_planning_agent_tools.py
pytest tests/integration/test_planning_agent_pipeline.py
```

### Test Structure

```
tests/
├── unit/                   # Agent tool tests (@pytest.mark.unit)
│   └── test_*_agent_tools.py
├── integration/            # Pipeline tests (@pytest.mark.integration)
│   └── test_*_agent_pipeline.py
└── fixtures/               # Shared test data
    └── mock_responses.py
```

### Writing Tests

**Unit Test Example:**
```python
import pytest

@pytest.mark.unit
def test_parse_description_tool():
    """Test Planning Agent parse tool with mock data."""
    result = parse_description("Build a todo app")
    assert isinstance(result, dict)
```

**Integration Test Example:**
```python
import pytest

@pytest.mark.integration
def test_planning_agent_pipeline():
    """Test Planning Agent end-to-end with mock LLM."""
    plan = planning_agent.run_sync("Build a todo app")
    assert isinstance(plan, ProjectPlan)
```
