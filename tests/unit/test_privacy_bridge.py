import pytest
from pathlib import Path
from unittest.mock import patch
from agents.orchestrator.privacy_bridge import PrivacyBridge
from core.state_manager import StateManager
from core.models import ModularEpic, EpicStatus

@pytest.fixture
def temp_project(tmp_path):
    project_dir = tmp_path / "bridge_test"
    project_dir.mkdir()
    return project_dir

def test_privacy_bridge_no_conflicts(temp_project):
    manager = StateManager(temp_project)
    manager.initialize("Test")
    
    bridge = PrivacyBridge(manager)
    # No frozen files yet
    assert bridge.verify_write_access(["src/NewFile.tsx"]) is True

def test_privacy_bridge_with_frozen_conflict_denied(temp_project):
    from unittest.mock import patch
    manager = StateManager(temp_project)
    manager.initialize("Test")
    
    epic = ModularEpic(
        id="EPIC_01",
        name="Core",
        description="Frozen module",
        status=EpicStatus.FROZEN,
        files=["src/App.tsx"]
    )
    manager.add_epic(epic)
    
    bridge = PrivacyBridge(manager)
    
    # Mock typer.confirm to return False (User says NO)
    with patch("typer.confirm", return_value=False):
        assert bridge.verify_write_access(["src/App.tsx"]) is False
        assert manager.load().get_epic("EPIC_01").status == EpicStatus.FROZEN

def test_privacy_bridge_with_frozen_conflict_approved(temp_project):
    from unittest.mock import patch
    manager = StateManager(temp_project)
    manager.initialize("Test")
    
    epic = ModularEpic(
        id="EPIC_01",
        name="Core",
        description="Frozen module",
        status=EpicStatus.FROZEN,
        files=["src/App.tsx"]
    )
    manager.add_epic(epic)
    
    bridge = PrivacyBridge(manager)
    
    # Mock typer.confirm to return True (User says YES)
    with patch("typer.confirm", return_value=True):
        with patch("typer.secho"):
            with patch("typer.echo"):
                assert bridge.verify_write_access(["src/App.tsx"]) is True
                assert manager.load().get_epic("EPIC_01").status == EpicStatus.ACTIVE
