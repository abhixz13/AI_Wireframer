import typer
import asyncio
import sys
import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables BEFORE importing any agents
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    load_dotenv(env_path)

# Add project root to path to ensure imports work if run as script
sys.path.append(str(Path(__file__).parent.resolve()))

from agents.orchestrator.agent import run_orchestrator, resume_modular_synthesis
from core.state_manager import StateManager
from core.models import EpicStatus

app = typer.Typer(
    help="Antigravity: The AI-Powered Prototype Builder (Plan C)",
    add_completion=False,
)

@app.command()
def new(
    description: str = typer.Argument(..., help="Text description of the app or path to a screenshot"),
    context: str = typer.Option("", "--context", "-c", help="Additional context or instructions"),
    skip_preview: bool = typer.Option(
        False, 
        "--skip-preview", 
        "-s", 
        help="Skip the preview loop and generate code directly (Plan A mode)"
    ),
    use_plan_c: bool = typer.Option(
        True,
        "--modular",
        "-m",
        help="Enable stateful modular synthesis (Plan C)"
    ),
    skip_validation: bool = typer.Option(
        False,
        "--skip-validation",
        "-v",
        help="Skip phase-wise visual validation (Plan C only)"
    ),
    output_dir: str = typer.Option(
        "output",
        "--output-dir",
        "-o",
        help="Base directory for the generated project"
    ),
):
    """
    Build a new React prototype.

    If 'description' is a path to an image, Antigravity will use the screenshot-to-prototype pipeline.
    Otherwise, it will use the text-to-prototype pipeline.
    """
    if skip_preview:
        typer.secho("⚡ Fast-path enabled: Skipping preview refinement (Plan A).", fg=typer.colors.YELLOW)
    else:
        typer.secho("🎨 Preview-first mode enabled (Plan B).", fg=typer.colors.CYAN)
        typer.echo("   A quick blueprint will be generated for your review before any code is written.")

    # Phase 1.7: CLI Validation Warning
    if skip_validation or skip_preview:
        typer.secho("\n⚠️  WARNING: Validation gates disabled", fg=typer.colors.YELLOW, bold=True)
        typer.echo("   Phase 1.7 plan validation: ENABLED (automatic)")
        if skip_preview:
            typer.echo("   Preview refinement: DISABLED (--skip-preview)")
        if skip_validation and use_plan_c:
            typer.echo("   Epic visual validation: DISABLED (--skip-validation)")
        typer.echo("\n   You are bypassing quality gates. Outputs may have defects.")

        if not typer.confirm("   Continue without full validation?", default=False):
            typer.secho("Cancelled by user.", fg=typer.colors.RED)
            raise typer.Exit(0)

    try:
        # Run the orchestrator
        result = asyncio.run(run_orchestrator(
            input_value=description,
            context=context,
            skip_preview=skip_preview,
            use_plan_c=use_plan_c,
            skip_epic_validation=skip_validation,
            output_dir=output_dir
        ))
        
        typer.secho("\n✅ Prototype successfully generated!", fg=typer.colors.GREEN, bold=True)
        typer.echo(f"📍 Project Path: {result['project_path']}")
        typer.echo(f"📂 Files created: {len(result['generated_files'])}")
        
        typer.secho("\nNext Steps:", bold=True)
        typer.echo(f"1. cd {result['project_path']}")
        typer.echo("2. npm install")
        typer.echo(f"3. {result['dev_command']}")

    except InterruptedError:
        typer.secho("\n❌ Generation cancelled by user.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    except Exception as e:
        typer.secho(f"\n💥 An error occurred: {str(e)}", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

@app.command()
def status(
    path: str = typer.Argument(..., help="Path to the project directory")
):
    """View the current build status of a modular project."""
    project_dir = Path(path)
    if not project_dir.exists():
        typer.secho(f"❌ Path {path} does not exist.", fg=typer.colors.RED)
        return

    try:
        manager = StateManager(project_dir)
        state = manager.load()
        
        typer.secho(f"\n📊 Project: {state.project_name}", bold=True, fg=typer.colors.CYAN)
        typer.echo(f"📍 Location: {project_dir.absolute()}")
        typer.echo(f"🛠️  Version: {state.version}")
        
        typer.echo("\n--- Epic Roadmap ---")
        for epic in state.epics:
            color = typer.colors.WHITE
            icon = "⚪"
            if epic.status == EpicStatus.FROZEN:
                color = typer.colors.GREEN
                icon = "✅"
            elif epic.status == EpicStatus.ACTIVE:
                color = typer.colors.YELLOW
                icon = "🏗️"
            
            typer.secho(f"{icon} {epic.id}: {epic.name:<30} [{epic.status.value.upper()}]", fg=color)
            
        frozen_count = len([e for e in state.epics if e.status == EpicStatus.FROZEN])
        total_count = len(state.epics)
        progress = (frozen_count / total_count) * 100 if total_count > 0 else 0
        
        typer.echo(f"\nOverall Progress: {progress:.1f}% ({frozen_count}/{total_count} epics frozen)")

    except Exception as e:
        typer.secho(f"❌ Failed to load project status: {e}", fg=typer.colors.RED)

@app.command()
def resume(
    path: str = typer.Argument(..., help="Path to the project directory"),
    skip_validation: bool = typer.Option(
        False,
        "--skip-validation",
        "-v",
        help="Skip phase-wise visual validation"
    ),
):
    """Resume a modular build from where it left off."""
    project_dir = Path(path)
    if not project_dir.exists():
        typer.secho(f"❌ Path {path} does not exist.", fg=typer.colors.RED)
        return

    try:
        result = asyncio.run(resume_modular_synthesis(
            project_dir=project_dir,
            skip_epic_validation=skip_validation
        ))
        
        typer.secho("\n✅ Prototype build resumed and completed!", fg=typer.colors.GREEN, bold=True)
        typer.echo(f"📍 Project Path: {result.project_path}")
    except Exception as e:
        typer.secho(f"\n💥 An error occurred during resume: {str(e)}", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

@app.command()
def build_epic(
    path: str = typer.Argument(..., help="Path to the project directory"),
    epic_id: str = typer.Argument(..., help="The ID of the epic to build (e.g. EPIC_01)"),
    skip_validation: bool = typer.Option(
        False,
        "--skip-validation",
        "-v",
        help="Skip visual validation"
    ),
):
    """Build or rebuild a specific modular epic."""
    project_dir = Path(path)
    if not project_dir.exists():
        typer.secho(f"❌ Path {path} does not exist.", fg=typer.colors.RED)
        return

    try:
        result = asyncio.run(resume_modular_synthesis(
            project_dir=project_dir,
            skip_epic_validation=skip_validation,
            target_epic_id=epic_id
        ))
        
        typer.secho(f"\n✅ Epic {epic_id} build complete!", fg=typer.colors.GREEN, bold=True)
    except Exception as e:
        typer.secho(f"\n💥 An error occurred during epic build: {str(e)}", fg=typer.colors.RED, bold=True)
        raise typer.Exit(code=1)

@app.command()
def version():
    """Show the current version of Antigravity."""
    typer.echo("Antigravity v0.3.0 (Plan C Stateful Modular Engine)")

if __name__ == "__main__":
    app()
