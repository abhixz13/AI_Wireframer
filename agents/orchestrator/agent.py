import os
import sys
import signal
from pathlib import Path
from typing import Dict, Any, Optional
from core.models import ProjectOutput, ProjectPlan, RouteSpec, ComponentHierarchy, EpicStatus
from .tools import (
    detect_input_type,
    load_input_content,
    validate_screenshot_path,
    generate_project_name,
    refine_project_plan
)

from agents.planning import run_planning_agent, run_modular_planning_agent
from agents.vision import run_vision_agent
from agents.component_design import run_component_design_agent
from agents.code_generator import run_code_generator_agent
from tools.drafting import generate_preview_html
from core.state_manager import StateManager
from agents.autonomous.sentinel import SentinelRegistry
from agents.autonomous.surgeon.patcher import SurgicalPatcher

from agents.validation import PlanValidator, PlanPatcher
from agents.planning.tools import extract_prompt_metadata
from .telemetry import TelemetryWriter # NEW


async def run_text_to_prototype(
    description: str,
    skip_preview: bool = False,
    use_plan_c: bool = False,
    skip_epic_validation: bool = False,
    output_dir: str = "output",
    telemetry: Optional[TelemetryWriter] = None # NEW
) -> ProjectOutput:
    """Execute text-to-prototype pipeline.

    Args:
        description: Natural language description
        skip_preview: If True, skip the interactive refinement loop

    Returns:
        ProjectOutput
    """
    # Step 1: Planning
    project_plan = await run_planning_agent(description)

    # Step 1.7: Validate-Then-Patch (Phase 1.7 integration)
    project_plan = await _validate_and_patch_plan(project_plan, description)

    # Step 2: Interactive Preview & Refinement (Optional)
    if not skip_preview:
        project_plan = await _interactive_refinement(project_plan)

    # NEW: Plan C Modular Path
    if use_plan_c:
        return await _run_modular_synthesis(
            description, 
            project_plan, 
            skip_epic_validation=skip_epic_validation,
            output_dir=output_dir,
            telemetry=telemetry
        )

    # Step 3: Code Generation (Plan A/B)
    try:
        if telemetry: telemetry.set_active_agent("Code Generator Agent")
        project_output = await run_code_generator_agent(
            project_plan, 
            frozen_files=None, 
            output_dir=output_dir,
            telemetry=telemetry
        )
        return project_output
    finally:
        if telemetry: telemetry.stop()


async def run_screenshot_to_prototype(
    screenshot_path: str, 
    context: str = "",
    skip_preview: bool = False,
    use_plan_c: bool = False,
    skip_epic_validation: bool = False,
    output_dir: str = "output",
    telemetry: Optional[TelemetryWriter] = None # NEW
) -> ProjectOutput:
    """Execute screenshot-to-prototype pipeline (Unified Pipeline)."""
    is_valid, error_msg = validate_screenshot_path(screenshot_path)
    if not is_valid:
        raise ValueError(error_msg)

    # Step 1: Vision - Extract structured data from screenshot
    wireframe_spec = await run_vision_agent(screenshot_path, context)
    
    # Step 2: Planning
    if use_plan_c:
        # Pass the visual spec string directly to the modular planner
        return await _run_modular_synthesis(
            description=context if context else "Follow the provided screenshot.",
            base_plan=None, # _run_modular_synthesis will regenerate via run_modular_planning_agent
            skip_epic_validation=skip_epic_validation,
            visual_reference=wireframe_spec.model_dump_json(),
            output_dir=output_dir,
            telemetry=telemetry # NEW
        )

    # Step 2 (Plan A/B): Planning - Synthesize user prompt with visual reference
    project_plan = await run_planning_agent(
        user_description=context if context else "Follow the provided screenshot layout and style.",
        visual_reference=wireframe_spec
    )

    # Step 2.7: Validate-Then-Patch (Phase 1.7 integration)
    full_description = context if context else "Follow the provided screenshot layout and style."
    project_plan = await _validate_and_patch_plan(project_plan, full_description)

    # Step 3: Interactive Preview & Refinement (Optional)
    if not skip_preview:
        project_plan = await _interactive_refinement(project_plan)

    # Step 4: Code Generation
    try:
        if telemetry: telemetry.set_active_agent("Code Generator Agent")
        project_output = await run_code_generator_agent(
            project_plan, 
            frozen_files=None, 
            output_dir=output_dir,
            telemetry=telemetry
        )
        return project_output
    finally:
        if telemetry: telemetry.stop()


async def _interactive_refinement(
    initial_plan: ProjectPlan, 
    frozen_files: List[str] = None
) -> ProjectPlan:
    """Interactive preview and refinement loop."""
    import webbrowser
    from typing import List
    
    plan = initial_plan
    iteration = 1
    
    # Ensure output directory exists for previews
    preview_dir = Path("output/previews")
    preview_dir.mkdir(parents=True, exist_ok=True)

    while True:
        # Generate and show preview
        preview_path = generate_preview_html(plan, preview_dir)
        print(f"\nPreview v{iteration} generated: {preview_path.absolute()}")
        
        # In a real environment, this might be handled by the interface (CLI or Web)
        # For now, we open the browser and wait for CLI input
        webbrowser.open(f"file://{preview_path.absolute()}")
        
        print("\nReview the preview in your browser.")
        choice = input("(a)pprove & build, (r)efine with feedback, or (c)ancel? ").lower()
        
        if choice == 'a':
            print("Proceeding to code generation...")
            return plan
        elif choice == 'r':
            feedback = input("What would you like to change? ")
            print(f"Refining plan (Iteration {iteration})...")
            plan = await refine_project_plan(plan, feedback, frozen_files=frozen_files)
            iteration += 1
        elif choice == 'c':
            print("Generation cancelled.")
            raise InterruptedError("User cancelled the generation process.")
        else:
            print("Invalid choice. Use 'a', 'r', or 'c'.")


async def run_orchestrator(
    input_value: str,
    context: str = "",
    skip_preview: bool = False,
    use_plan_c: bool = False,
    skip_epic_validation: bool = False,
    output_dir: str = "output"
) -> Dict[str, Any]:
    """Main orchestrator entry point.

    Args:
        input_value: Text or screenshot path (can be .md or .txt file)
        context: Optional context
        skip_preview: If True, skip the interactive refinement loop

    Returns:
        Dict with project info
    """
    # Load file content if input is a .md or .txt file
    actual_input = load_input_content(input_value)

    input_type = detect_input_type(input_value)

    # Phase 0: Initialize Telemetry (Phase E)
    ui_public_path = Path("output/antigravity-ui/public")
    telemetry = TelemetryWriter(ui_public_path)

    # Register signal handlers for clean exit
    def handle_interrupt(sig, frame):
        if telemetry:
            telemetry.log_event("SYSTEM", "Process interrupted (SIGINT/SIGTERM)")
            telemetry.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, handle_interrupt)
    signal.signal(signal.SIGTERM, handle_interrupt)

    telemetry.log_event("SYSTEM", f"Starting build workflow for {input_type}")

    try:
        if input_type == "screenshot":
            project_output = await run_screenshot_to_prototype(
                input_value,
                context,
                skip_preview=skip_preview,
                use_plan_c=use_plan_c,
                skip_epic_validation=skip_epic_validation,
                output_dir=output_dir,
                telemetry=telemetry
            )
        else:
            project_output = await run_text_to_prototype(
                actual_input,
                skip_preview=skip_preview,
                use_plan_c=use_plan_c,
                skip_epic_validation=skip_epic_validation,
                output_dir=output_dir,
                telemetry=telemetry
            )
    except Exception as e:
        if telemetry: telemetry.log_event("CRASH", f"Orchestrator error: {str(e)}")
        raise e
    finally:
        if telemetry: telemetry.stop()

    return {
        "project_path": project_output.project_path,
        "input_type": input_type,
        "generated_files": project_output.generated_files,
        "dependencies": project_output.dependencies,
        "build_command": project_output.build_command,
        "dev_command": project_output.dev_command,
        "plan_used": "modular_synthesis" if use_plan_c else "final_refined_plan"
    }


async def _run_modular_synthesis(
    description: str, 
    base_plan: Optional[ProjectPlan] = None,
    skip_epic_validation: bool = False,
    visual_reference: Optional[str] = None,
    output_dir: str = "output",
    telemetry: Optional[TelemetryWriter] = None # NEW
) -> ProjectOutput:
    """Internal loop for Plan C modular builds."""
    import time
    start_time = time.time()
    
    print("🌀 Initiating Plan C: Stateful Modular Synthesis...")
    
    # 1. Spec Forge
    modular_plan = await run_modular_planning_agent(description, visual_reference=visual_reference)
    
    # 2. State Initialization
    # FORCE KEBAB-CASE for directory naming to avoid split-brain issues
    import re
    def to_kebab(s): return re.sub(r'[\s_]+', '-', s.lower()).strip('-')
    
    project_name = to_kebab(modular_plan.plan.project_name)
    # Use the plan's project name to ensure consistency with scaffolding
    project_dir = Path(output_dir) / project_name
    project_dir.mkdir(parents=True, exist_ok=True)
    
    manager = StateManager(project_dir)
    state = manager.initialize(project_name, base_plan=modular_plan.plan)
    
    for epic in modular_plan.epics:
        manager.add_epic(epic)
        
    print(f"✅ Spec Forge Complete. {len(modular_plan.epics)} Epics defined.")
    
    # Generate MODULAR_SPEC.md for the user
    spec_path = project_dir / "MODULAR_SPEC.md"
    with open(spec_path, "w") as f:
        f.write(f"# Modular Specification: {state.project_name}\n\n")
        f.write(f"**Strategy:** Plan C (Modular Synthesis)\n\n")
        f.write("## Epic Roadmap\n")
        for epic in modular_plan.epics:
            f.write(f"### {epic.id}: {epic.name}\n")
            f.write(f"- **Description:** {epic.description}\n")
            f.write(f"- **Files:** {', '.join(epic.files)}\n")
            f.write(f"- **Dependencies:** {', '.join(epic.dependencies) if epic.dependencies else 'None'}\n\n")

    # 3. Epic Build Loop
    return await _execute_modular_loop(
        manager, 
        modular_plan.plan, 
        skip_epic_validation, 
        start_time=start_time,
        output_dir=output_dir,
        telemetry=telemetry # NEW
    )


async def resume_modular_synthesis(
    project_dir: Path,
    skip_epic_validation: bool = False,
    target_epic_id: Optional[str] = None
) -> ProjectOutput:
    """Resume a modular build from an existing state."""
    import time
    start_time = time.time()
    print(f"🌀 Resuming Plan C build in {project_dir}...")
    
    manager = StateManager(project_dir)
    state = manager.load()
    
    if not state.base_plan:
        raise ValueError("Cannot resume: Existing state is missing the base project plan.")
        
    return await _execute_modular_loop(manager, state.base_plan, skip_epic_validation, target_epic_id, start_time=start_time)


async def _execute_modular_loop(
    manager: StateManager,
    base_plan: ProjectPlan,
    skip_epic_validation: bool = False,
    target_epic_id: Optional[str] = None,
    start_time: float = None,
    output_dir: str = "output",
    telemetry: Optional[TelemetryWriter] = None # NEW
) -> ProjectOutput:
    """The core execution loop for modular synthesis, shared by new and resume flows."""
    from .privacy_bridge import PrivacyBridge
    import time
    from .telemetry import TelemetryWriter # NEW
    bridge = PrivacyBridge(manager)
    project_dir = manager.project_path
    
    generated_files = ["MODULAR_SPEC.md", ".antigravity/state.json"]
    
    # 0. Initialize Telemetry (Phase E)
    # Target the separate UI project's public folder
    if not telemetry:
        ui_public_path = Path("output/antigravity-ui/public")
        telemetry = TelemetryWriter(ui_public_path)
    
    telemetry.log_event("SYSTEM", f"Starting build for {manager.project_path.name}")
    
    # Filter epics
    if target_epic_id:
        epic = manager.current_state.get_epic(target_epic_id)
        if not epic:
            raise ValueError(f"Target epic {target_epic_id} not found in state.")
        epics_to_build = [epic]
        print(f"🎯 Targeting single epic: {epic.id} - {epic.name}")
    else:
        epics_to_build = [e for e in manager.current_state.epics if e.status != EpicStatus.FROZEN]
    
    if not epics_to_build and not target_epic_id:
        print("✅ All epics are already FROZEN. Jumping to final synthesis.")
    
    first_visual_time = None
    
    for i, epic in enumerate(epics_to_build):
        print(f"\n🚀 Building Epic: {epic.id} - {epic.name}...")
        
        # Calculate CDR (Context Density Ratio)
        # Ratio of total project files to files being edited in this epic
        total_files = len(os.listdir(project_dir)) if project_dir.exists() else 1
        active_files = len(epic.files)
        cdr = total_files / active_files if active_files > 0 else 1
        print(f"📊 CDR: {cdr:.2f} (Context isolation density)")

        # Phase 4: Impact Assessment
        from core.impact_mapper import ImpactMapper
        mapper = ImpactMapper(manager.current_state)
        report = mapper.assess_epic_impact(epic)
        
        if report.frozen_impacts:
            print(f"⚠️  Impact Alert: Building this epic will affect frozen files: {report.frozen_impacts}")
            print(f"   Reasoning: {report.reasoning}")

        manager.activate_epic(epic.id)
        
        # Determine frozen files for this pass
        frozen_files = manager.current_state.get_frozen_files()
        
        # Verify access (Privacy Bridge)
        # We check both the epic's files and any frozen impacts found by the mapper
        all_required_files = list(set(epic.files + report.frozen_impacts))
        if not bridge.verify_write_access(all_required_files):
            print(f"🛑 Access denied for epic {epic.id}. Skipping...")
            continue
            
        # In a real build, we would filter the plan to just this epic 
        # or instruct the code generator to focus on 'epic.files'.
        # For now, we simulate the code generation for the epic.
        print(f"🏗️ Generating code for {len(epic.files)} files...")
        
        # We pass the full plan but restrict the agent via the system prompt (frozen_files)
        # This is where Phase 2 (Immutable Operations) happens.
        if telemetry: telemetry.set_active_agent("Code Generator Agent")
        epic_output = await run_code_generator_agent(
            base_plan, 
            frozen_files=frozen_files,
            output_dir=output_dir,
            telemetry=telemetry
        )
        
        generated_files.extend(epic_output.generated_files)
        
        # Phase 3: Visual Verification (Epic Gate) - Now with D1 & D2 Integration by Sentinel
        if not skip_epic_validation:
            print(f"👁️  Phase Gate (D2): Entering Visual Verification for '{epic.name}'...")
            
            # Ensure dependencies installed
            if not (project_dir / "node_modules").exists():
                print("📦 Initializing project dependencies (first-time setup)...")
                import subprocess
                subprocess.run(["npm", "install"], cwd=str(project_dir), capture_output=True)
            
            from tools.demo_agent import verify_epic_ui
            test_route = epic.test_route if epic.test_route else "/"
            
            # Build Attempt
            telemetry.record_build(crashed=False) # Assume success initially
            
            # --- D1: Sentinel Build Monitor ---
            # The verify_epic_ui tool now internally uses Sentinel
            # If the build crashes, it catches it.
            diagnostic = verify_epic_ui(
                project_path=str(project_dir.absolute()),
                route=test_route,
                epic_id=epic.id
            )
            
            # Check for Sentinel-reported crashes
            if diagnostic.get("error"):
                print(f"🛑 D1 Sentinel Alert: Build failed for {epic.name}")
                telemetry.record_build(crashed=True) # Correction: it crashed
                telemetry.log_event("CRASH", str(diagnostic['error'])[:100]) # Log short error
                
                # --- D3: Surgical Self-Healing ---
                import re
                error_msg = str(diagnostic['error'])
                
                # Case 1: ReferenceError (Missing Symbol)
                ref_match = re.search(r"ReferenceError: (\w+) is not defined", error_msg)
                
                # Case 2: Redeclaration Error (Duplicate Import)
                redecl_match = re.search(r"Identifier ['\"](\w+)['\"] has already been declared", error_msg)
                
                # Case 3: Resolver Error (Broken Import Path)
                resolve_match = re.search(r"Failed to resolve import ['\"](.+?)['\"] from ['\"](.+?)['\"]", error_msg)
                
                success = False
                if ref_match:
                    missing_symbol = ref_match.group(1)
                    telemetry.log_event("DIAGNOSIS", f"Missing symbol: {missing_symbol}")
                    target_file = project_dir / "src" / "App.tsx" 
                    patch_stmt = f"import {{ {missing_symbol} }} from 'lucide-react';" 
                    success = SurgicalPatcher.add_import(target_file, patch_stmt)
                    if success: telemetry.log_event("SURGERY", f"Injected {missing_symbol}")
                
                elif redecl_match:
                    duplicate_id = redecl_match.group(1)
                    telemetry.log_event("DIAGNOSIS", f"Duplicate ID: {duplicate_id}")
                    # Usually breaks App.tsx in our scaffold
                    target_file = project_dir / "src" / "App.tsx"
                    success = SurgicalPatcher.remove_duplicate_import(target_file, duplicate_id)
                    if success: telemetry.log_event("SURGERY", f"Removed duplicate {duplicate_id}")
                
                elif resolve_match:
                    invalid_import = resolve_match.group(1)
                    failing_file = resolve_match.group(2)
                    telemetry.log_event("DIAGNOSIS", f"Broken path: {invalid_import}")
                    
                    target_file = project_dir / failing_file
                    success = SurgicalPatcher.relocate_import(target_file, invalid_import, project_dir)
                    if success: telemetry.log_event("SURGERY", f"Relocated {invalid_import}")

                if success:
                    print("🔄 Retrying verification...")
                    retry_diag = verify_epic_ui(str(project_dir.absolute()), test_route, epic.id)
                    if not retry_diag.get("error"):
                        # Verify screenshot shows actual content (not blank screen)
                        screenshot_path = retry_diag.get("screenshot")
                        is_blank = False
                        if screenshot_path:
                            screenshot_size = os.path.getsize(screenshot_path) if os.path.exists(screenshot_path) else 0
                            # Blank screens typically produce tiny screenshots (<5KB)
                            is_blank = screenshot_size < 5000

                        if is_blank:
                            print("⚠️  Build stable but UI appears blank (screenshot < 5KB)")
                            telemetry.log_event("HEAL_INCOMPLETE", "Surgery fixed errors but UI is blank")
                            telemetry.record_heal(success=False)
                        else:
                            print("🎉 Auto-Healing SUCCESS!")
                            telemetry.record_heal(success=True)
                            diagnostic = retry_diag
                    else:
                        telemetry.log_event("FAIL", "Surgery failed to fix the build.")
                else:
                    telemetry.log_event("FAIL", "No surgery available for this error.")
                
                if diagnostic.get("error"):
                    # Only ask user if Auto-Heal failed
                    choice = input("Build crashed and Auto-Heal failed. (r)etry manual fix, (s)kip: ").lower()
                    if choice == 's':
                        print("⏩ Skipping verification.")
                    elif choice == 'r':
                        input("Press Enter after you manually fix the code...")
            else:
                # Success path
                screenshot_path = diagnostic.get("screenshot")
                if screenshot_path:
                    print(f"✅ Screenshot captured: {screenshot_path}")

                    # Track TTFV
                    import time
                    if i == 0 and start_time and not first_visual_time:
                        first_visual_time = time.time() - start_time
                        print(f"⏱️  TTFV: {first_visual_time:.2f}s (Time to First Visual)")
                    
                    print(f"\nReview the live capture of '{epic.name}' at:")
                    print(f"📁 {screenshot_path.absolute()}")
                    
                    choice = input(f"Does the '{epic.name}' epic look correct? (y)es, (r)efine, (s)kip: ").lower()
                    if choice == 'r':
                        feedback = input("What needs to be fixed? ")
                        print(f"🔄 Refining epic {epic.name}... (Not implemented in this demo)")
                        pass
                else:
                    print("⚠️  No screenshot returned (Blank output?)")
        else:
            print(f"⏩ Passing Epic Gate for '{epic.name}' (Validation Bypassed).")

        # Phase Gate: Freeze after each epic
        manager.freeze_epic(epic.id)
        print(f"✅ Epic {epic.id} completed and FROZEN.")

    # 4. Final Synthesis Pass (Phase 4)
    print("\n🌀 Final Synthesis & Healing...")
    
    # Import Fixer (The Healer)
    from tools.import_fixer import ImportFixer
    fixer = ImportFixer(str(project_dir.absolute()))
    fixed_files = fixer.fix_all_files()
    if fixed_files:
        print(f"🩹 Healed {len(fixed_files)} files with broken imports.")

    # Stop any lingering Sentinels
    SentinelRegistry.stop_monitoring()

    if telemetry:
        telemetry.log_event("SYSTEM_COMPLETE", f"Prototype successfully generated for {manager.project_path.name}")
        telemetry.set_active_agent("IDLE")
        telemetry.clear_active_tool()

    return ProjectOutput(
        project_path=str(project_dir.absolute()),
        generated_files=list(set(generated_files)),
        dependencies=base_plan.dependencies
    )


async def _validate_and_patch_plan(
    plan: ProjectPlan,
    original_prompt: str,
) -> ProjectPlan:
    """Phase 1.7: Validate-Then-Patch integration.

    Validates the generated plan using hybrid heuristics + LLM checks.
    If validation fails, applies surgical patches to fix issues.

    Args:
        plan: Generated ProjectPlan from Planning Agent
        original_prompt: User's original description

    Returns:
        Validated and potentially patched ProjectPlan
    """
    # Get API key from environment
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("⚠️  ANTHROPIC_API_KEY not set, skipping Phase 1.7 validation")
        return plan

    # Initialize validator and patcher
    validator = PlanValidator(api_key=api_key)
    patcher = PlanPatcher(api_key=api_key)

    # Extract metadata for heuristic validation
    metadata = extract_prompt_metadata(original_prompt)

    print("🔍 Phase 1.7: Validating plan quality...")

    # Run validation
    report = await validator.validate(plan, original_prompt, metadata)

    print(f"   Heuristic Score: {report.heuristic_score:.2f}")
    print(f"   Semantic Score: {report.semantic_score:.2f}")
    print(f"   Final Score: {report.score:.2f} (threshold: 0.90)")
    print(f"   Cost: ${report.cost_usd:.4f}")

    if report.passed:
        print("✅ Plan validation passed!")
        return plan

    # Validation failed - show issues
    print(f"⚠️  Plan validation failed with {len(report.issues)} issue(s):")
    for i, issue in enumerate(report.issues[:3], 1):  # Show first 3 issues
        print(f"   {i}. [{issue.severity.upper()}] {issue.description}")

    if len(report.issues) > 3:
        print(f"   ... and {len(report.issues) - 3} more")

    print("\n🔧 Applying surgical patches...")

    # Apply patches
    patch_result = await patcher.patch(plan, report, original_prompt)

    if patch_result.success:
        print(f"✅ Plan patched successfully!")
        print(f"   Applied {len(patch_result.applied_fixes)} fix(es):")
        for fix in patch_result.applied_fixes[:3]:
            print(f"   - {fix}")
        print(f"   Cost: ${patch_result.cost_usd:.4f}")
        return patch_result.patched_plan
    else:
        print(f"⚠️  Patching failed: {patch_result.error_message}")
        print("   Continuing with original plan...")
        return plan


__all__ = ["run_orchestrator", "run_text_to_prototype", "run_screenshot_to_prototype", "resume_modular_synthesis"]
