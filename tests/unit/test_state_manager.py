import pytest
from pathlib import Path
import shutil
from core.state_manager import StateManager
from core.models import ModularEpic, EpicStatus

@pytest.fixture
def temp_project(tmp_path):
    project_dir = tmp_path / "test_project"
    project_dir.mkdir()
    return project_dir

def test_state_manager_lifecycle(temp_project):
    manager = StateManager(temp_project)
    
    # 1. Initialize
    manager.initialize("Test Project")
    assert manager.state_file.exists()
    assert manager.current_state.project_name == "Test Project"
    
    # 2. Add Epic
    epic = ModularEpic(
        id="EPIC_01",
        name="Dashboard",
        description="Landing page with charts",
        files=["src/pages/Dashboard.tsx", "src/components/Chart.tsx"]
    )
    manager.add_epic(epic)
    
    # 3. Reload and verify
    new_manager = StateManager(temp_project)
    state = new_manager.load()
    assert len(state.epics) == 1
    assert state.epics[0].status == EpicStatus.PENDING
    
    # 4. Activate Epic
    manager.activate_epic("EPIC_01")
    assert manager.current_state.get_epic("EPIC_01").status == EpicStatus.ACTIVE
    assert manager.current_state.current_epic_id == "EPIC_01"
    
    # 5. Freeze Epic
    manager.freeze_epic("EPIC_01")
    assert manager.current_state.get_epic("EPIC_01").status == EpicStatus.FROZEN
    assert manager.current_state.current_epic_id is None
    
    # 6. Verify Frozen Files list
    frozen_files = manager.current_state.get_frozen_files()
    assert "src/pages/Dashboard.tsx" in frozen_files
    assert "src/components/Chart.tsx" in frozen_files
    assert len(frozen_files) == 2

def test_state_manager_register_files(temp_project):
    manager = StateManager(temp_project)
    manager.initialize("File Project")
    
    epic = ModularEpic(
        id="EPIC_01",
        name="Core",
        description="Shared utilities"
    )
    manager.add_epic(epic)
    
    manager.register_files("EPIC_01", ["src/utils/auth.ts"])
    manager.register_files("EPIC_01", ["src/utils/api.ts", "src/utils/auth.ts"]) # Test de-duplication
    
    state = manager.load()
    assert len(state.get_epic("EPIC_01").files) == 2
    assert "src/utils/auth.ts" in state.get_epic("EPIC_01").files
