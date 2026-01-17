"""Privacy Bridge - Enforces immutability for frozen files (Plan C)."""
import typer
from typing import List, Set
from pathlib import Path
from core.state_manager import StateManager
from core.models import EpicStatus

class PrivacyBridge:
    """Guardian for frozen/committed files."""

    def __init__(self, state_manager: StateManager):
        self.state_manager = state_manager

    def verify_write_access(self, target_files: List[str]) -> bool:
        """
        Check if any of the target files are currently FROZEN.
        If frozen files are detected, prompt the user for consent.
        
        Returns:
            True if all files are accessible or user granted permission to 'thaw'.
            False if user denied permission.
        """
        state = self.state_manager.load()
        frozen_files = set(state.get_frozen_files())
        
        # Identify which target files are actually frozen
        conflicts = [f for f in target_files if f in frozen_files]
        
        if not conflicts:
            return True

        # Prompt user with the specific friendly text
        typer.secho(f"\n⚠️  Caution: Modifying committed features!", fg=typer.colors.YELLOW, bold=True)
        typer.echo(f"The following files are part of a stable module:")
        for f in conflicts:
            typer.echo(f"  - {f}")
            
        confirm = typer.confirm(
            "\nThis is a committed feature. Are you sure to change it? We have to evaluate dependencies.",
            default=False
        )
        
        if confirm:
            self._thaw_files(conflicts)
            return True
        
        return False

    def _thaw_files(self, files: List[str]):
        """Internal logic to move files from FROZEN back to ACTIVE/PENDING."""
        state = self.state_manager.current_state
        for file_path in files:
            # Find the epic that owns this file
            for epic in state.epics:
                if file_path in epic.files and epic.status == EpicStatus.FROZEN:
                    typer.echo(f"❄️  Thawing Epic '{epic.name}' to allow modifications...")
                    epic.status = EpicStatus.ACTIVE # Re-activate for modification
                    
        self.state_manager.save()
        typer.secho("✅ Files successfully 'thawed' for this session.", fg=typer.colors.GREEN)
