"""State Manager - Handles persistence of the modular build state (Plan C)."""
import json
from pathlib import Path
from typing import Optional, List

from core.models import ProjectState, ModularEpic, EpicStatus, ProjectPlan

class StateManager:
    """Manages the .antigravity/state.json file for a project."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.state_dir = project_path / ".antigravity"
        self.state_file = self.state_dir / "state.json"
        self.current_state: Optional[ProjectState] = None

    def initialize(self, project_name: str, base_plan: Optional[ProjectPlan] = None) -> ProjectState:
        """Create a new state for a fresh project."""
        self.state_dir.mkdir(parents=True, exist_ok=True)
        
        self.current_state = ProjectState(
            project_name=project_name,
            epics=[],
            base_plan=base_plan
        )
        self.save()
        return self.current_state

    def load(self) -> ProjectState:
        """Load the existing state from the project directory."""
        if not self.state_file.exists():
            raise FileNotFoundError(f"No state file found at {self.state_file}")
            
        with open(self.state_file, "r") as f:
            data = json.load(f)
            self.current_state = ProjectState(**data)
            
        return self.current_state

    def save(self) -> None:
        """Persist the current state to disk."""
        if not self.current_state:
            raise ValueError("No state to save. Call initialize() or load() first.")
            
        self.state_dir.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, "w") as f:
            # We use model_dump_json() for clean pydantic serialization, 
            # then reload to write pretty-printed json for human readability
            state_dict = json.loads(self.current_state.model_dump_json())
            json.dump(state_dict, f, indent=2)

    def activate_epic(self, epic_id: str) -> None:
        """Set an epic to ACTIVE status and mark it as the current focus."""
        if not self.current_state:
            self.load()
            
        epic = self.current_state.get_epic(epic_id)
        if not epic:
            raise ValueError(f"Epic {epic_id} not found in state.")
            
        # Ensure only one is active at a time
        for e in self.current_state.epics:
            if e.status == EpicStatus.ACTIVE:
                e.status = EpicStatus.PENDING
                
        epic.status = EpicStatus.ACTIVE
        self.current_state.current_epic_id = epic_id
        self.save()

    def freeze_epic(self, epic_id: str) -> None:
        """Mark an epic as FROZEN (Approved & Read-Only)."""
        if not self.current_state:
            self.load()
            
        epic = self.current_state.get_epic(epic_id)
        if not epic:
            raise ValueError(f"Epic {epic_id} not found in state.")
            
        epic.status = EpicStatus.FROZEN
        if self.current_state.current_epic_id == epic_id:
            self.current_state.current_epic_id = None
            
        self.save()

    def add_epic(self, epic: ModularEpic) -> None:
        """Add a new epic to the project plan."""
        if not self.current_state:
            self.load()
            
        # Check for duplicates
        if self.current_state.get_epic(epic.id):
            return # Already exists
            
        self.current_state.epics.append(epic)
        self.save()

    def register_files(self, epic_id: str, files: List[str]) -> None:
        """Associate a list of files with a specific epic."""
        if not self.current_state:
            self.load()
            
        epic = self.current_state.get_epic(epic_id)
        if not epic:
            raise ValueError(f"Epic {epic_id} not found.")
            
        # Update file list, avoiding duplicates
        existing_files = set(epic.files)
        existing_files.update(files)
        epic.files = list(existing_files)
        self.save()
