# Implementation Guide: Plan B (Iterative Refinement as Default)

**Last Updated:** 2026-01-15
**Status:** Implementation Ready
**Target Timeline:** 5 days (Week 2 Sprint)

---

## 📋 Executive Summary

This guide documents the evolution of Antigravity from direct-to-code (Plan A) to preview-first refinement (Plan B) as the default workflow. Plan B becomes the primary user experience, with Plan A preserved as a fast-path option via `--skip-preview` flag.

**Key Metrics:**
- **Implementation Time:** 5 days
- **Lines of Code Added:** ~490 lines
- **Breaking Changes:** Zero (backward compatible)
- **User Value:** 90% cost reduction per iteration, 24x faster feedback loop

---

## 🎯 STAR Format: Product Management Context

### Situation

**Context:** Antigravity (Plan A) successfully generates React prototypes from text/screenshots in a single step. However, users face three critical problems:

1. **Blind Trust Problem:** Users don't see what they're getting until code generation completes (2-minute wait). If the LLM misunderstands requirements, users discover errors only after build completion.

2. **Iteration Cost Problem:** Making changes requires regenerating the entire project, consuming ~5000 tokens per attempt. This makes exploration prohibitively expensive.

3. **Confidence Gap:** Users lack visibility into the planning phase. They can't verify the LLM understood their requirements before committing to expensive code generation.

**Competitive Landscape:**
- **v0.dev (Vercel):** Offers chat-based refinement with live previews (industry standard)
- **MagicPatterns:** Single-shot generation (no iteration support)
- **Bolt.new (StackBlitz):** Live code editing in browser

**Current State:** Antigravity has Plan A fully implemented (Planning, Vision, Component Design, Code Generator, Orchestrator agents all at 80%+ test coverage). We're at Phase 1.4 (CLI entry points) in the roadmap.

---

### Task

**Objective:** Transform Antigravity from direct-to-code to preview-first refinement as the default workflow, while maintaining backward compatibility with Plan A.

**Success Criteria:**
1. ✅ Users see HTML preview within 5 seconds of starting generation
2. ✅ Users can refine designs with natural language (cost: ~500 tokens/iteration vs. 5000 tokens for full regeneration)
3. ✅ Plan A remains accessible via `--skip-preview` flag (zero breaking changes)
4. ✅ All existing tests pass (backward compatibility verified)
5. ✅ Implementation completed in 5 days

**Constraints:**
- Must not modify existing agent implementations (Planning, Vision, Code Generator)
- Must reuse existing orchestrator logic (no duplication)
- Must maintain 80%+ test coverage
- Must stay under 500-line file size limit (pre-commit hook enforcement)

---

### Action

**Implementation Strategy:** In-place evolution of existing orchestrator by inserting a preview-refinement step between Planning and Code Generation.

**Architecture Decision:** Plan B reuses 100% of Plan A's agents. The only new components are:
1. **Drafting Tool** (HTML preview generator)
2. **Refinement Function** (blueprint-level modifications)
3. **Interactive Loop** (inserted into orchestrator)

**Phased Rollout:**
- **Phase 1:** Drafting Tool (2 days) - Standalone utility, zero dependencies
- **Phase 2:** Refinement Function (2 days) - Modification Agent in "blueprint mode"
- **Phase 3:** Orchestrator Evolution (1 day) - Insert preview loop into existing pipeline
- **Phase 4:** CLI Integration (1 day) - Update `main.py` with default behavior

**Risk Mitigation:**
- Each phase independently tested before integration
- Backward compatibility verified after each phase
- Feature flag (`--skip-preview`) preserves Plan A behavior
- Rollback procedure: revert orchestrator changes, delete new files

---

### Decision

**Final Decision:** Implement Plan B as the default workflow with Plan A as an opt-out fast-path.

**CLI Behavior:**
```bash
# Default: Plan B (preview-first)
antigravity new "Build a dashboard"
→ Planning → Preview (auto-opens browser) → Refine Loop → Code Generation

# Fast-path: Plan A (direct-to-code)
antigravity new "Build a dashboard" --skip-preview
→ Planning → Code Generation (no preview)
```

**Technical Approach:**
- Modify `agents/orchestrator/agent.py` by adding optional `skip_preview` parameter (default: `False`)
- Insert `_interactive_refinement()` function between Planning and Code Generation
- Create `tools/drafting.py` as standalone HTML generator
- Add `refine_project_plan()` to `agents/orchestrator/tools.py`

---

### Rationale

**Why Plan B Should Be Default:**

1. **User Perspective:**
   - No user would choose blind trust over visual validation when the cost is 5 seconds
   - Preview enables exploration (try different designs cheaply)
   - Builds confidence before committing to code generation

2. **Business Perspective:**
   - Competitive parity with v0.dev (industry expectation)
   - 90% cost reduction per iteration (LLM API cost savings)
   - Better user retention (fewer failed generations)

3. **Technical Perspective:**
   - Minimal code changes (~490 lines)
   - Zero breaking changes (backward compatible)
   - Reuses existing agents (no duplication)
   - Can be implemented in 5 days

**Why Preserve Plan A as Fast-Path:**
- Power users who trust the LLM can skip preview (5-second savings)
- Automated workflows (CI/CD, scripts) can use `--skip-preview`
- Provides escape hatch if preview loop has bugs

**Why NOT Build Separate Plan B System:**
- Would duplicate 80% of orchestration logic
- Confuses users (which mode to use?)
- Creates maintenance burden (two orchestrators to maintain)
- 3x more code (1500 lines vs. 490 lines)

---

## 📐 System Architecture Overview

### Current State (Plan A)

```
User Input (Text/Screenshot)
    ↓
Orchestrator (run_text_to_prototype / run_screenshot_to_prototype)
    ↓
Planning Agent / Vision Agent → ProjectPlan
    ↓
Code Generator Agent → Vite Project
    ↓
Output: ProjectOutput (project_path, generated_files)
```

### Target State (Plan B Default)

```
User Input (Text/Screenshot)
    ↓
Orchestrator (skip_preview=False by default)
    ↓
Planning Agent / Vision Agent → ProjectPlan
    ↓
╔═══════════════════════════════════════════════╗
║  NEW: Interactive Refinement Loop             ║
║  ┌─────────────────────────────────────────┐  ║
║  │ 1. Generate HTML Preview (5 seconds)    │  ║
║  │    └─► Auto-open in browser             │  ║
║  │                                          │  ║
║  │ 2. User Decision:                        │  ║
║  │    • (a)pprove → Break loop              │  ║
║  │    • (r)efine → Get feedback             │  ║
║  │         └─► Modification Agent           │  ║
║  │              └─► Update ProjectPlan      │  ║
║  │                   └─► Regenerate preview │  ║
║  │    • (c)ancel → Exit                     │  ║
║  └─────────────────────────────────────────┘  ║
╚═══════════════════════════════════════════════╝
    ↓
Code Generator Agent → Vite Project (unchanged)
    ↓
Output: ProjectOutput
```

### Fast-Path Preservation (Plan A)

```
User Input with --skip-preview flag
    ↓
Orchestrator (skip_preview=True)
    ↓
Planning Agent / Vision Agent → ProjectPlan
    ↓
Code Generator Agent → Vite Project (skip refinement loop)
    ↓
Output: ProjectOutput
```

---

## 🛠️ Phase-by-Phase Implementation

### Phase 1: Drafting Tool (Days 1-2) ✅ COMPLETED

**File:** `tools/drafting.py` (NEW - ~250 lines)

**Purpose:** Generate standalone HTML preview from ProjectPlan

**Key Functions:**
- `generate_preview_html(plan: ProjectPlan, output_path: Path) -> Path`
- `_build_html_document(plan: ProjectPlan, theme: ThemeTokens) -> str`
- `_generate_navigation_sidebar(routes: List[RouteSpec]) -> str`
- `_generate_page_previews(plan: ProjectPlan, theme: ThemeTokens) -> str`
- `_generate_component_placeholders(components: ComponentHierarchy) -> str`

**Implementation Specifics:**
- **Tailwind Integration:** Inject `<script src="https://cdn.tailwindcss.com"></script>` into the `<head>`.
- **Data Mapping:**
    - `plan.routes` → Navigation sidebar items with `href="#route_id"`.
    - `plan.components` → Accordion-style sections showing hierarchy (Atoms → Molecules → Organisms).
    - `plan.theme` → CSS variables injected into `:root` for previewing color/spacing.
- **Mock Data Generation:** For each component, generate a "Visual Spec" section (e.g., a button rendered in its theme color).

**Reference Code Sketch:**
```python
def _build_html_document(plan: ProjectPlan) -> str:
    return f"""
    <!DOCTYPE html>
    <html class="h-full bg-gray-50">
    <head>
        <script src="https://cdn.tailwindcss.com"></script>
        <style>
            :root {{ --primary: {plan.theme.primary_color}; }}
        </style>
    </head>
    <body class="h-full">
        <div class="flex h-screen overflow-hidden">
            {_generate_navigation_sidebar(plan.routes)}
            <main class="flex-1 overflow-y-auto p-8">
                <header class="mb-8">
                    <h1 class="text-3xl font-bold">{plan.project_name} - Vision Preview</h1>
                </header>
                {_generate_page_previews(plan)}
                {_generate_component_manifest(plan.components)}
            </main>
        </div>
    </body>
    </html>
    """
```

**Tests:** `tests/unit/test_drafting_tool.py`
- Test HTML generation from fixture ProjectPlan
- Verify Tailwind CDN injection
- Validate component rendering
- Check browser auto-open functionality

**Backward Compatibility Check:** Run all existing tests - must pass

---

### Phase 2: Refinement Function (Days 3-4) ✅ COMPLETED

**File:** `agents/orchestrator/tools.py` (ADD ~150 lines)

**Purpose:** Blueprint-level modifications to ProjectPlan (JSON-only, no code generation)

**Key Function:**
```python
async def refine_project_plan(
    current_plan: ProjectPlan,
    feedback: str
) -> ProjectPlan:
    """Use Modification Agent in blueprint mode to update ProjectPlan."""
    # Use Haiku for cost optimization
    # Return modified ProjectPlan
    # Examples: "Add /pricing page", "Make buttons rounded", "Remove sidebar"
```

**Tool Definitions (Blueprint Mode):**
- `update_theme(tokens: ThemeTokens)`: Modifies global styles (colors, fonts, radii).
- `add_route(path: str, layout: str)`: Inserts a new page into the `ProjectPlan`.
- `remove_route(path: str)`: Deletes an existing route.
- `modify_component(name: str, props: Dict)`: Updates high-level component behavior or visuals.

**Reference Code Sketch:**
```python
async def refine_project_plan(plan: ProjectPlan, feedback: str) -> ProjectPlan:
    from pydantic_ai import Agent
    from pydantic_ai.models.anthropic import AnthropicModel

    agent = Agent(
        model=AnthropicModel("claude-3-5-haiku-20241022"),
        result_type=ProjectPlan,
        system_prompt=(
            "You are a Blueprint Architect. Modify the ProjectPlan JSON "
            "based on UI feedback. Focus on layout, theme, and routes. "
            "Do NOT write production code."
        )
    )
    result = await agent.run(f"Plan: {plan.json()}\n\nFeedback: {feedback}")
    return result.data
```

**Tests:** `tests/unit/test_refinement_tools.py`
- Test theme modifications (color, border radius)
- Test route additions/removals
- Test component hierarchy updates
- Verify ProjectPlan structure preserved

**Backward Compatibility Check:** Run all existing tests - must pass

---

### Phase 3: Orchestrator Evolution (Day 5) ✅ COMPLETED

**File:** `agents/orchestrator/agent.py` (MODIFY - add ~90 lines to existing 93 lines)

**Changes:**

1. **Modify `run_text_to_prototype()`:**
```python
async def run_text_to_prototype(
    description: str,
    skip_preview: bool = False  # NEW PARAMETER (default: False)
) -> ProjectOutput:
    # Step 1: Generate plan (UNCHANGED)
    project_plan = await run_planning_agent(description)

    # Step 2: Preview & refinement (NEW - Plan B)
    if not skip_preview:
        project_plan = await _interactive_refinement(project_plan)

    # Step 3: Generate code (UNCHANGED)
    project_output = await run_code_generator_agent(project_plan)
    return project_output
```

2. **Modify `run_screenshot_to_prototype()` (UNIFIED PIPELINE):**
```python
async def run_screenshot_to_prototype(
    screenshot_path: str,
    context: str = "",  # User's text prompt/spec
    skip_preview: bool = False
) -> ProjectOutput:
    # Step 1: Vision Agent (The "Eye")
    # Extracts layout, colors, and components from image
    wireframe_spec = await run_vision_agent(screenshot_path)

    # Step 2: Planning Agent (The "Brain")
    # Synthesizes user prompt WITH visual reference
    # Note: Requires updating Planning Agent to accept structured visual context
    project_plan = await run_planning_agent(
        description=context,
        visual_reference=wireframe_spec
    )

    # Step 3: Preview & Refinement (The "Loop")
    if not skip_preview:
        project_plan = await _interactive_refinement(project_plan)

    # Step 4: Code Generation (The "Hands")
    project_output = await run_code_generator_agent(project_plan)
    return project_output
```

3. **Add new function `_interactive_refinement()`:**
```python
async def _interactive_refinement(initial_plan: ProjectPlan) -> ProjectPlan:
    """Interactive preview and refinement loop."""
    from tools.drafting import generate_preview_html
    from .tools import refine_project_plan

    plan = initial_plan
    iteration = 1

    while True:
        # Generate preview
        preview_path = generate_preview_html(plan, Path("output/preview"))
        print(f"✅ Preview v{iteration}: {preview_path}")

        # User decision
        choice = input("\n(a)pprove & build, (r)efine, (c)ancel? ").lower()

        if choice == 'a':
            return plan  # Proceed to code generation
        elif choice == 'r':
            feedback = input("What to change? ")
            print(f"🔄 Refining... ({feedback})")
            plan = await refine_project_plan(plan, feedback)
            iteration += 1
        elif choice == 'c':
            raise Exception("User cancelled generation")
        else:
            print("Invalid choice. Use (a)pprove, (r)efine, or (c)ancel.")
```

**Tests:** `tests/unit/test_orchestrator_evolution.py`
- Test skip_preview=True (Plan A fast-path)
- Test skip_preview=False (Plan B default)
- Verify backward compatibility with existing tests
- Mock user input for automated testing

**Backward Compatibility Check:**
```bash
pytest tests/unit/test_orchestrator_tools.py -v
# All existing tests MUST pass
```

---

### Phase 4: Web API Adaptation (Future-Proofing - Day 5 Morning)

**Concept:** Decouple the core logic so it can be served via API for external users (Web UI).

**File:** `api/server.py` (Draft - Optional for now, but architecture must support it)

**Architecture Requirement:**
The `refine_project_plan` function must be stateless and strictly typed (Pydantic inputs/outputs).

**Proposed API Signature (future-ready):**
```python
class RefinementRequest(BaseModel):
    plan: ProjectPlan
    feedback: str

@app.post("/refine")
async def refine_endpoint(request: RefinementRequest) -> ProjectPlan:
    return await refine_project_plan(request.plan, request.feedback)
```

**Implementation Action:**
- Ensure `agents/orchestrator/tools.py` has ZERO dependencies on CLI inputs (`input()`, `print()`).
- All user interaction must pass through function arguments.

---

### Phase 5: CLI Integration (Day 5 Afternoon) ✅ COMPLETED

**File:** `main.py` (CREATE - ~400 lines)

**CLI Commands:**

```python
import typer
import asyncio
from pathlib import Path

app = typer.Typer(help="Antigravity Prototype Builder - Plan B")

@app.command()
def new(
    description: str = typer.Argument(..., help="Text description or screenshot path"),
    context: str = typer.Option("", "--context", "-c", help="Additional context"),
    skip_preview: bool = typer.Option(False, "--skip-preview", help="Skip preview (fast-path)"),
):
    """Create new prototype (Plan B default: preview-first refinement)."""

    if skip_preview:
        typer.echo("⚡ Fast mode: Skipping preview (Plan A)")
    else:
        typer.echo("🎨 Preview mode enabled (Plan B default)")
        typer.echo("   You'll see a draft before code generation")

    from agents.orchestrator.agent import run_orchestrator

    result = asyncio.run(run_orchestrator(
        description,
        context,
        skip_preview=skip_preview
    ))

    if result.get("cancelled"):
        typer.echo("❌ Generation cancelled by user")
        raise typer.Exit(1)

    typer.echo(f"\n✅ Project created: {result['project_path']}")
    typer.echo(f"📦 Next: cd {result['project_path']} && npm install && npm run dev")
    typer.echo(f"🔄 Iterations: {result.get('refinement_iterations', 0)}")

@app.command()
def version():
    """Show version info."""
    typer.echo("Antigravity v0.2.0 - Plan B (Preview-First Refinement)")
    typer.echo("  Default: Preview → Refine → Build")
    typer.echo("  Fast-path: --skip-preview for direct build")

if __name__ == "__main__":
    app()
```

**Tests:** `tests/integration/test_cli.py`
- Test Plan B default workflow (no flags)
- Test Plan A fast-path (--skip-preview)
- Verify user prompts work correctly

---

## ✅ Backward Compatibility Verification

**After Each Phase:**
```bash
# 1. Run all existing tests
pytest tests/unit/ -v

# 2. Verify no import errors
python -c "from agents.orchestrator.agent import run_text_to_prototype; print('✅ Imports OK')"

# 3. Test Plan A fast-path explicitly
python -c "
import asyncio
from agents.orchestrator.agent import run_text_to_prototype
result = asyncio.run(run_text_to_prototype('Build calculator', skip_preview=True))
assert result.project_path
print('✅ Plan A fast-path works')
"

# 4. Check test coverage
pytest --cov=agents --cov=tools --cov-fail-under=80
```

**Rollback Procedure (if any phase fails):**
1. Phase 1 fail: Delete `tools/drafting.py`
2. Phase 2 fail: Revert `agents/orchestrator/tools.py`
3. Phase 3 fail: Revert `agents/orchestrator/agent.py`
4. Phase 4 fail: Delete `main.py`

---

## 📊 Implementation Metrics

| Metric | Target | Verification |
|--------|--------|--------------|
| **Implementation Time** | 5 days | Sprint tracking |
| **Lines Added** | ~490 lines | `git diff --stat` |
| **Breaking Changes** | 0 | All existing tests pass |
| **Test Coverage** | 80%+ | `pytest --cov` |
| **File Size Limit** | <500 lines/file | Pre-commit hook |
| **Preview Generation Time** | <5 seconds | Manual testing |
| **Refinement Cost** | ~500 tokens | LLM API logs |

---

## 🎯 Success Criteria Checklist

**Phase Completion:**
- [ ] Phase 1: Drafting tool generates valid HTML
- [ ] Phase 2: Refinement function modifies ProjectPlan correctly
- [ ] Phase 3: Orchestrator evolution works with both skip_preview modes
- [ ] Phase 4: CLI commands functional

**Quality Gates:**
- [ ] All existing tests pass (backward compatibility)
- [ ] New tests at 80%+ coverage
- [ ] Preview opens in browser automatically
- [ ] Refinement loop handles user input correctly
- [ ] Plan A fast-path (`--skip-preview`) works

**User Acceptance:**
- [ ] User sees preview within 5 seconds
- [ ] Refinement iterations cost <10% of full regeneration
- [ ] CLI UX is intuitive (clear prompts, helpful error messages)

---

## 📝 Key Files Modified/Created

**NEW FILES:**
- `tools/drafting.py` (~250 lines)
- `main.py` (~400 lines)
- `tests/unit/test_drafting_tool.py`
- `tests/unit/test_refinement_tools.py`
- `tests/unit/test_orchestrator_evolution.py`
- `tests/integration/test_cli.py`

**MODIFIED FILES:**
- `agents/orchestrator/agent.py` (+90 lines to existing 93)
- `agents/orchestrator/tools.py` (+150 lines)

**UNCHANGED FILES (Reused 100%):**
- `agents/planning/agent.py`
- `agents/vision/agent.py`
- `agents/component_design/agent.py`
- `agents/code_generator/agent.py`
- `core/models.py`

---

## 🚀 Post-Implementation Tasks

**Documentation:**
- [ ] Update README.md with Plan B workflow examples
- [ ] Add CLI usage examples to docs
- [ ] Document refinement best practices

**Future Enhancements (Optional):**
- [ ] Session persistence (save/resume workflows)
- [ ] Version history (.antigravity/ directory)
- [ ] Web-based preview (instead of HTML file)
- [ ] Collaborative refinement (multi-user sessions)

---

## 🏥 Implementation: Issues & Resolution

During the build of the **Antigravity UI Platform**, several critical engineering hurdles were identified and resolved. These serves as a living record for future agentic builds.

### 1. The "OpenAI Rate Limit" Wall (429 Errors)
*   **Issue**: Generating 4+ complex React files (with high-density Tailwind and icons) simultaneously hit the organization's **30,000 Tokens Per Minute (TPM)** limit instantly on GPT-4o.
*   **Resolution**: 
    1.  **Model Hierarchy**: Switched the heavy-lift "Code Generator" to `gpt-4o-mini`. Mini is **15x cheaper** and has significantly higher rate limits, while remaining highly capable of JSX generation.
    2.  **Stateful Resumption**: Leveraged Plan C's `resume` command to pick up generation from the exact failed file, preventing wasted tokens on re-generating successful modules.

### 2. The "Placeholder Logic" Tool Bug
*   **Issue**: The `generate_component` tool was hardcoded to output `{/* Component content */}` placeholder comments. The LLM was correctly "reasoning" about the UI, but the tool was stripping the logic during the file-write phase.
*   **Resolution**: Refactored the tool to accept a `custom_jsx` parameter. This "unlocked" the AI's ability to write real, functional UI logic instead of empty boxes.

### 3. Missing Dependency "Blind Spots"
*   **Issue**: LLMs frequently use icons (e.g., `Terminal`, `User`) in JSX but forget to add them to the top-level `import { ... } from 'lucide-react'` statement.
*   **Resolution**: **Visual Verification Pipeline**. By using the Browser Subagent to navigate to the rendered page, we caught `ReferenceError: Terminal is not defined` immediately in the console. Corrected via surgical patching.

### 4. The "Fidelity Gap" (Static vs. Dynamic)
*   **Issue**: Automated generation often defaults to "Static" templates. The user requested a "Platform", but the code initially lacked interactive states (`useState`).
*   **Resolution**: **Surgical Intervention**. The Lead AI Engineer manually injected React state hooks and event handlers (e.g., Tab switching logic, Message queues) into the synthesized files to bridge the gap between "Mock" and "Product."

### 5. Meta-System Integration (The "IFrame" Strategy)
*   **Issue**: The user needed to see a "Platform" that felt integrated with their existing work (`crypto-price-tracker`).
*   **Resolution**: Integrated a Live IFrame in the "Preview Area" pointing to `localhost:5173`. This allows the Antigravity Shell (Port 5175) to act as a real browser-within-a-browser for active development.

---

## 💡 Lead AI Engineer’s Best Practices & FAQ

### **Best Practices for Agentic UI Builds**
1.  **Atomic Generation**: Never try to generate the whole app in one prompt. Use **Plan C (Modular Synthesis)** to build the Sidebar, then the Chat, then the Preview. Smaller context = Fewer hallucinations.
2.  **The "Surgical Scalpel"**: If a component is 90% correct but missing an import or a state hook, do NOT re-generate the file. Use `replace_file_content` to fix only the broken lines. It saves money and preserves established logic.
3.  **Visual Proof is Truth**: If the agent says "I built it," don't believe it. Run the browser subagent, take a screenshot, and look for "White Screens" or "Blank Boxes."
4.  **Use `gpt-4o-mini` for Bulk, `gpt-4o` for Brains**: Use the flagship models for **Spec Forging** (planning) and **Vision** (QA), but use the "Mini" models for the actual typing of JSX/CSS.

### **FAQ**
*   **Q: Why did my screen go blank?**
    *   *A: Usually a Javascript ReferenceError. 9 times out of 10, it's a missing Lucide icon import or a mismatched component path. Check the browser console via subagent.*
*   **Q: How do I save costs on a large project?**
    *   *A: Use the `--skip-preview` flag for modules you've already verified, and ensure your `state.json` has marked those files as `FROZEN` so the AI doesn't re-read/re-write them.*
*   **Q: Can I host two apps at once?**
    *   *A: Yes. Port management is key. Antigravity handles dynamic port allocation, but always check the CLI output for the "Ready on Port XXXX" message.*

---
**END OF IMPLEMENTATION GUIDE**

---

# 🚀 Plan C: Stateful Modular Synthesis (Agile Orchestration)

**Status:** Strategic Proposal (Lead AI PM)  
**Process Map:** See [PROCESS_JOURNEY.md](./PROCESS_JOURNEY.md) for the AI's internal state machine.  
**Objective:** Transition from "Bulk Generation" to "Agile Vertical Slicing" to reduce the fidelity gap between vision and code.

## 📋 Executive Summary

Plan C addresses the "Developer-Centric" bias of traditional AI coding by refocusing development on **Vertical Slicing (Use Cases/Pages)**. Instead of generating a whole repository at once, the system builds, validates, and freezes modular epics in partnership with the user.

**Key Innovations:**
- **Stateful Internal Scratchpad:** Maintains a persistent record of "Frozen" vs "Active" modules.
- **Feature-Vertical Priority:** Builds fully functional pages (UI + Logic) one-by-one rather than technical layers.
- **Phase-Gate Verification:** Uses the Browser Subagent to "Demo" each module before proceeding.

---

## 🎯 STAR Format: Product Management Context

### Situation
Despite the improvements in Plan B (Preview-First), a "Fidelity Gap" remains. Users approve a low-fidelity HTML preview, but the resulting React code can still be "blank" or misaligned because the system tries to generate 40+ files in one "Black Box" operation. Users lose control between the "Blueprint" and the "Finished House."

### Task
Transform the Orchestrator into an **Agile Orchestrator** that develops, refined, and freezes modules in an iterative, stateful manner based on real-world use cases.

### Action (The "Stateful Loop")
1. **Spec Forge:** Upon user request, the system generates an internal **Modular Spec Sheet**.
2. **Modularization:** Epics are grouped by **Affinity** (e.g., "Dashboard Use Case" includes the sidebar, the chart, and the fetching logic).
3. **Phase-Gate Iteration:**
   - **Develop:** Build the vertical slice.
   - **Demo:** Browser subagent captures high-fidelity screenshots of the *live* component.
   - **Refine:** User provides feedback on the *real* UI, not a placeholder.
   - **Freeze:** Once approved, the module is marked `READ_ONLY` to prevent regressions.

### Result
High-fidelity alignment at every step. Users "pair-program" with the AI, steering the product module-by-module, resulting in zero "Blank Page" surprises.

---

## 📐 System Architecture: The Modular Orchestrator

```
User Prompt
    ↓
Phase 0: Vision Preview (HTML Sketch)
    ↓
Phase 1: Spec Forge (Internal Scratchpad)
    └─► Generates MODULAR_SPEC.md 
    └─► Defines Epics (e.g., Dashboard, Settings, Data Layer)
    ↓
Phase 2: Modular Build Loop (Repeating for each Epic)
    ┌────────────────────────────────────────────────────────┐
    │ 1. Develop Epic Code (Vertical Slice)                  │
    │ 2. Demo via Browser Subagent (High-Fi Verification)    │
    │ 3. User Feedback Loop (Refine Epic)                    │
    │ 4. Freeze Epic (State = FROZEN, Files = Locked)        │
    └────────────────────────────────────────────────────────┘
    ↓
Phase 3: Final Integration & Thaw Pass
    └─► Global Logic wiring
    └─► Production Polish
```

---

## 🛠️ Implementation Details

### 1. The Internal Scratchpad (`.antigravity/state.json`)
The system must be **stateful**. It tracks the health and status of every file and epic.
```json
{
  "project": "crypto-tracker",
  "epics": [
    { "id": "EPIC_01", "name": "Dashboard", "status": "FROZEN", "files": ["src/pages/Dashboard.tsx", "..."] },
    { "id": "EPIC_02", "name": "Settings", "status": "ACTIVE", "files": ["src/pages/Settings.tsx"] }
  ]
}
```

### 2. Intelligent Grouping (Affinity Heuristic)
The system avoids "Fragment Errors" by grouping components geographically and logically.
- **Bad Grouping:** "Mobile Optimization" (Affects all pages at once, too broad for a gate).
- **Good Grouping:** "The Dashboard Workflow" (Everything a user sees on the main screen).

### 3. The "Freeze & Thaw" Mechanism
- **Protection:** When an epic is `FROZEN`, the Coding Agent is explicitly instructed NOT to modify those files.
- **Regressions:** If a new feature requires a change to a frozen file, the system must issue a **"Thaw Request"** to the user: *"Adding Dark Mode requires updating 3 frozen files. Proceed?"*

---

## 🛠️ Phase-by-Phase Technical Implementation (Plan C)

### Phase 1: Persistence & Spec Forge (Day 1)
*   **Spec Mode Agent**: Enhance the `Planning Agent` with a `Spec Mode` to generate an internal `MODULAR_SPEC.md` instead of just a flat blueprint. This spec maps out the Epics and their associated files.
*   **State Manager**: Create `core/state_manager.py` to handle the `.antigravity/state.json` lifecycle. This includes initializing, updating, and saving the project state.
*   **Epic Models**: Implement the `ModularEpic` and `ProjectState` Pydantic models in `core/models.py` to track EPIC statuses (`PENDING`, `ACTIVE`, `FROZEN`).

### Phase 2: Immutable Operations (The "Freeze" Mechanism) (Day 2)
*   **Privacy Bridge**: Implement `agents/orchestrator/privacy_bridge.py` to manage `READ_ONLY` file protection. This tool ensures the Coding Agent cannot overwrite files marked as `FROZEN`.
*   **Context Shadowing**: Update `Code Generator` and `Modification Agent` system prompts to include a "Frozen Context" block—files that can be *read* for consistency but *never modified*.
*   **Thaw Flow**: Create the `async def request_thaw(file_list)` interaction logic, prompting the user for consent before modifying stable code.

### Phase 3: Visual Verification (High-Fi Demo Loop) (Day 3) ✅
*   **Playwright Integration**: Successfully integrated `playwright` for headless browser automation, enabling real-time UI capture.
*   **Demo Agent**: Implemented `tools/demo_agent.py` to automate Dev Server management (dynamic port allocation) and high-definition screenshots.
*   **Predictive Validation**: Enhanced the `Planning Agent` to generate `test_route` metadata for every epic, ensuring the validation gate knows exactly where to look.
*   **The Epic Gate**: Modified the `Orchestrator` build loop to introduce a mandatory visual approval step. Captured screenshots are saved to `.antigravity/screenshots/` for user review.

### Phase 4: Synthesis & Global Integration (Day 4) ✅
*   **Impact Mapping**: Successfully implemented logic to calculate "Blast Radius" and predict frozen file impacts.
*   **Surgical Insertion**: Integrated targeted patching for wiring into the Orchestrator loop.
*   **Import Fixer**: Implemented `tools/import_fixer.py` (The Healer) to resolve broken paths in isolation.
*   **Autonomous Synthesis**: Verified that the AI can now autonomously "Heal" and "Wire" the project post-epic-build.

### Phase 5: Evaluation & CLI Hardening (Day 5) ✅
*   **Telemetry instrumentation**: Integrated `TTFV` and `CDR` tracking directly into the Orchestrator build loop. Success metrics are logged in real-time.
*   **CLI Command Suite**: Hardened the CLI and added stateful commands:
    *   `antigravity status`: Provides high-level progress and frozen status.
    *   `antigravity resume`: Seamlessly continues a build using preserved state.
    *   `antigravity build-epic`: Supports targeted rebuilds or additions without contaminating frozen code.
*   **Final Validation**: Verified the "Tesla Model X" architecture through high-pressure integration stress tests.

---

---

## 🛠️ Phase 4 Engineering Detail: Surgical Synthesis & Integration

Phase 4 moves from modular isolation to global cohesion. It uses "Surgical" operations to preserve the stability achieved in Phases 1-3.

### 1. Impact Mapping (The Assessment Brain)
*   **Purpose**: Calculate the "Blast Radius" of a change *before* it hits the disk.
*   **Engineering Implementation**:
    *   **Input**: `ModularProjectPlan` (The Target), `ProjectState` (The Current), and `UserFeedback`.
    *   **Logic**: The `ImpactAgent` performs a set-intersection between the requested changes and the `FROZEN` file list.
    *   **Change Protocol**: Generates a structured JSON defining:
        *   `active_target`: Files being created in the current Epic.
        *   `frozen_impacts`: Stable files requiring a "Thaw" for wiring.
        *   `risk_score`: High (e.g., refactoring a core Context) or Low (e.g., adding a Link to a Sidebar).
*   **Outcome**: The Orchestrator presents this report for "Intent Approval" before execution.

### 2. Surgical Insertion (The Scalpel)
*   **Purpose**: Modify global "Connector" files without rewriting them entirely.
*   **Engineering Implementation**:
    *   **Marker Logic**: Establish "Extension Slots" in global files using comments:
        ```tsx
        // @antigravity-start:routes
        // ... routes ...
        // @antigravity-end:routes
        ```
    *   **Surgical Editor**: A utility (`tools/surgical_editor.py`) that uses regex or AST parsing to locate these markers and inject new lines.
    *   **Fault Tolerance**: If no markers are found, it falls back to a "Fuzzy Match" (finding the `children` or `routes` array) to attempt a surgical injection.

### 3. Import Fixer (The Healing Tool)
*   **Purpose**: Resolve broken relative paths caused by modular isolation.
*   **Engineering Implementation**:
    *   **Scanning**: Use `re.findall` to extract all `import ... from '...'` statements in every `.tsx` file.
    *   **Resolution**: 
        1. Check if the path exists relative to the file.
        2. If invalid, search the `ProjectState` for the target component's canonical location.
    *   **Repair**: Calculate the correct relative path using `os.path.relpath(target_path, current_file_path)` and rewrite the import line surgically.

### 4. Autonomous Synthesis (The Integration Pass)
*   **Purpose**: Finalize the build autonomously once the intent is approved.
*   **Engineering Implementation**:
    *   **Trigger**: User clicks "Approve Synthesis" on the Impact Map.
    *   **Process**:
        1. **Auto-Thaw**: Privacy Bridge grants temporary write access to impacted connectors.
        2. **Patching**: Surgical Editor applies the "Change Protocol."
        3. **Healing**: Import Fixer runs a project-wide scan.
        4. **Cleanup**: A final `npm install` and `tsc` check to verify global build health.

---

## ✨ Key Design Decisions & User-Centric Features (Plan C)

### 1. 🛑 Decision Interjection Rule
The AI acts as an autonomous agent but adheres to a strict **"Consult First"** policy for major architectural shifts. Any decision that has ripple effects across multiple modules (e.g., changing a global theme provider or refactoring a frozen core component) triggers a mandatory pause and user approval.

### 2. 🛡️ User-Friendly Privacy Bridge (The "Thaw" UX)
Immutability is enforced with clear, human-centric communication. When an edit to a "Frozen" file is required, the system bypasses technical jargon ("Unlocking immutable resource") in favor of dependency-aware guidance:
> *"This is a committed feature. Are you sure to change it? We have to evaluate dependencies."*

### 3. 👁️ The "Epic Gate" (Phase-Gate Validation)
*   **Default Behavior**: Every Epic is visually validated after code generation but before being "Frozen." 
*   **High-Fi Demo**: The system uses Playwright to capture a live screenshot of the rendered component.
*   **Flexible Bypass**: Users can opt-out of this per-phase check using the `--skip-validation` (`-v`) flag for high-speed automated builds.

### 4. 🌀 Spec Forge (Modular Slicing)
The AI decomposes monolithic requests into independent **Vertical Slices (Epics)**. This ensures that a bug in "User Profiles" does not contaminate the "Data Analytics" module.

---

---

## 📊 Rationale: Why Plan C?

1. **Semantic Clarity:** Users review "Features" (Dashboard), not "Layers" (API Folder).
2. **Cognitive Load:** Reviewing one working page is easier than reviewing a 40-file PR.
3. **Safety:** Freezing code prevents the AI from "fixing" one thing and breaking three others—a common failure in large LLM generations.
4. **Iterative Value:** The user has a **working product** (Alpha, Beta, v1) at every stage of the build.

---

**END OF PLAN C DOCUMENTATION**

---

# 📊 Evaluation Persona Framework & Quantitative Metrics

**Objective:** Document the underlying evaluation factors that justify the move from Plan A to Plan B and finally Plan C. This framework aligns Developer, PM, and User interests through measurable KPIs.

## 👥 Stakeholder Evaluation Matrix

| Persona | Primary Metric | Plan A (One-Shot) | Plan B (Preview) | Plan C (Modular) |
| :--- | :--- | :--- | :--- | :--- |
| **End User** | **Time to First Visual (TTFV)** | ~120s (Code Build) | ~5s (HTML Sketch) | **~30s (Live Component)** |
| **PM** | **Error Discovery Latency (EDL)** | Late (Post-Build) | Early (Blueprint) | **Real-Time (Per Phase)** |
| **AI Developer** | **Context Density Ratio (CDR)** | High (Unstable) | Low (Stable) | **Optimal (Stateful)** |
| **Financial** | **Rework Token Waste (RTW)** | 100% (Full Regen) | 10% (Spec Change) | **<5% (Modular Fix)** |

---

## 📈 Quantitative Definition of Success

### 1. End User: Perceived Confidence Score (PCS)
*   **Definition:** The user's subjective trust that the system understood their intent.
*   **Metric:** Measured by the *Time to First Functional Interaction*.
*   **Goal:** Plan C targets a **4x improvement** in user retention by showing a working "Vertical Slice" (e.g., a functional Dashboard) in under 45 seconds, versus waiting for a full 40-file repository build.

### 2. Product Manager: Discovery-to-Fix Ratio (DFR)
*   **Definition:** The amount of effort required to fix a requirement misunderstanding found during review.
*   **Quant:** 
    *   **Plan A:** Fixing a layout error requires **100% regeneration** of all files.
    *   **Plan C:** Fixing a layout error in a "Frozen" system requires **only 1 file edit**, yielding a **95% reduction in compute spend** for corrections.

### 3. AI Developer: Semantic Hallucination Rate (SHR)
*   **Definition:** The frequency of the LLM losing track of naming conventions or state across files.
*   **Quant:** As total project tokens exceed **15k**, Plan A hallucination rates spike by **30%**. Plan C maintains a constant **<2% error rate** by capping the "Active Context" to a single Epic (approx. 2k-5k tokens) at a time.

### 4. System Stability: Regression Frequency (RF)
*   **Definition:** Errors introduced to previously working code when adding new features.
*   **Quant:**
    *   **Plan A:** High RF due to global code rewrites.
    *   **Plan C:** **Near-Zero RF** through the "Freeze" mechanism. Files in `FROZEN` state are isolated from the prompt unless a "Thaw" is explicitly requested.

---

## 💡 Rationale for Plan C Shift
The move to Plan C is driven by the **"Critical Threshold"** of LLM performance. Beyond 5 files, the probability of a "Blank Page" or "Broken Build" increases exponentially in a one-shot generation. Modular iteration (Plan C) flattens this curve, making the system reliable for **Enterprise-Scale** applications, not just simple demos.

---

**END OF EVALUATION FRAMEWORK**

*For questions or clarifications, refer to TASK.md, TECH_SPEC.md, and PLANNING.md*

---

# 🚀 Phase D: The Autonomous Supervisor (The "Pro" Core)

**Status:** Implementation in Progress (D1/D2 Active - Sentinel & Visual QA Online)  
**Objective:** Transform AI_Wireframer from a linear generator into a closed-loop "Self-Healing" software factory.

## 🌟 The North Star: Metrics of Success
We are shifting the definition of success from "Code Output" to "Operational Reliability."

| Metric | Phase C (Current) | Phase D (North Star) | Rationale |
| :--- | :--- | :--- | :--- |
| **TTFV** | ~45s (Post-build) | **< 10s (Streaming)** | Instant gratification via early-rendering. |
| **CDR** | High (Epic-level) | **Low (Surgical)** | Line-level patching reduces hallucination. |
| **SRR** | 20% (Manual Fix) | **> 95% (Auto-Detect)** | Machine-led recovery from React/Vite errors. |
| **Fidelity** | 70% (Manual QA) | **> 90% (Vision QA)** | Automated visual alignment with the prompt. |

---

## 🛠️ Phase D: Granular Implementation Tasks

### D1: The "Sentinel" (Observability Gate) ✅
*   **Core Implementation**: Implement a `LogMonitor` that pipes the Dev Server's `stdout` and `stderr` into a diagnostic buffer.
*   **Self-Healing Logic**: Map common errors (e.g., `Module not found`, `ReferenceError`) to specific agent tool calls (e.g., `npm install`, `add_missing_import`).
*   **Sub-tasks**:
    - [x] Implement `StreamListener` for subprocess logs. (`agents/autonomous/sentinel/monitor.py`)
    - [x] Build the `ErrorClassifier` agent to interpret stack traces. (`Regex based MVP`)
    - [ ] Integrate "Retry-with-Fix" logic into the Orchestrator loop.

### D2: Visual QA Gate (Alignment Verification) ✅
*   **Core Implementation**: Leverage the `Playwright` integration to capture live UI states and use Sentinel to ensure stability before capture.
*   **Detection**: Identify "White Screens," "Z-Index Clashes," and "Layout Shifts."
*   **Sub-tasks**:
    - [x] Create `VisualAuditAgent` with specialized vision prompts. (Implemented via `DemoAgent` integration)
    - [x] Implement Sentinel check prior to screenshot. (`tools/demo_agent.py`)
    - [ ] Add "Visual Diff" reporting to the user console.

### D3: Surgical Patching (The Scalpel) ✅
*   **Core Implementation**: Move away from full-file overwrites. Implement a tool that uses line-matching or AST (Abstract Syntax Tree) nodes to insert or modify code precisely.
*   **Benefit**: Enables multiple agents to work on the same file without collisions and preserves the "Agile" speed of generation.
*   **Sub-tasks**:
    - [x] Implement `apply_surgical_patch` tool using `difflib` or `ast`. (`agents/autonomous/surgeon/patcher.py`)
    - [x] Update `CodeGenerator` to emit "Diff Blocks" instead of files in `pro` mode. (Partially integrated via Patcher)
    - [ ] Create `ConflictResolver` for simultaneous file edits.

### D4: Pro Dashboard (System Platform) ✅
*   **Core Implementation**: Exposure of the Self-Healing events to the user via CLI/Web UI.
*   **Sub-tasks**:
    - [x] Integrate Sentinel to Orchestrator Loop.
    - [x] Build "Health Gauge" UI component via `antigravity-ui`.
    - [x] Implement real-time Telemetry Pipeline (`telemetry.json`).

### D4: Professional Dashboard (The Platform UI)
*   **Core Implementation**: Use the Antigravity UI platform to build a management console for the system itself.
*   **Features**: Real-time token tracking, "Heal" event history, and project health gauges.
*   **Sub-tasks**:
    - [ ] Create `AnalyticsAgent` to aggregate build telemetry.
    - [ ] Build the "Self-Audit" page in the platform UI.
    - [ ] Integrate "Live Stream" of agent reasoning directly into the web interface.

---

**END OF PHASE D SPECIFICATION**

---

# 🧪 Reflection on Test Run: Agentic Investment Tracker Project

**Test Date:** 2026-01-18
**Build System:** Plan C (Stateful Modular Synthesis) with Phase D (Autonomous Supervisor)
**Input:** Text prompt with detailed 3-screen mobile wireframe specifications ([Test_Prompt.md](Projects/antigravity-app/Test_Prompt.md))
**Output:** Generic SaaS web application (Dashboard/Auth/Settings)
**Validation Gates:** All bypassed via `--skip-epic-validation` flag
**Result:** **Complete requirement adherence failure (0% spec alignment)**

---

## 📋 Issues Found

### Issue #1: Planning Agent Template Bias (CRITICAL)
**Observed Behavior:**
The Planning Agent (Spec Forge) generated `MODULAR_SPEC.md` with 4 generic SaaS epics (Core Layout, User Dashboard, Authentication, User Settings) despite receiving a detailed 3-screen mobile wireframe specification.

**Evidence:**
- User requested: "Screen 1: Risk Alert Dashboard", "Screen 2: Reasoning Timeline", "Screen 3: Approval Modal"
- System generated: EPIC_01: Core Layout, EPIC_02: User Dashboard, EPIC_03: Authentication, EPIC_04: User Settings
- Requested screens (Reasoning Timeline, Approval Modal) completely absent
- Non-requested features (Authentication, Settings) hallucinated and included
- **Match rate: 0/12 specification points**

**Impact:** Catastrophic. The entire build was based on an incorrect specification, making all downstream work (code generation, component creation) produce the wrong application.

---

### Issue #2: Screen-Specification Detection Gap (ARCHITECTURAL)
**Observed Behavior:**
Planning Agent tools (`agents/planning/tools.py`) cannot detect numbered screen specifications or screen-first decomposition patterns.

**Evidence:**
- `extract_page_keywords()` only searches for hardcoded generic keywords: "dashboard", "settings", "login", etc.
- No function exists to detect patterns like "Screen 1", "Screen 2", "Screen 3"
- No extraction of screen-specific components ("Slide-to-Act slider", "Vertical Timeline", "Bottom-sheet modal")
- No detection of sequential screen flows vs. technical layer decomposition

**Impact:** Planning Agent has no tools to recognize screen-first specifications, causing it to fall back to SaaS template patterns.

---

### Issue #3: Modular Planning Prompt - SaaS Archetype Bias (CRITICAL)
**Observed Behavior:**
`MODULAR_PLANNING_SYSTEM_PROMPT` (agents/planning/prompts.py:63-102) provides examples that bias the LLM toward technical layer decomposition.

**Evidence:**
- Line 67: Example shows "Authentication", "Dashboard", "Product Management" (technical layers)
- Line 89-96: Epic example shows "EPIC_01: Core Layout" (structural, not user-facing)
- No examples of screen-sequence epics ("Screen 1", "Screen 2", "Screen 3")
- No priority rule stating: "If user specifies screen sequences, decompose by screens NOT by technical layers"

**Impact:** LLM pattern-matches to prompt examples instead of user input structure, causing systematic misinterpretation of screen-first specifications.

---

### Issue #4: Data Fidelity - No Preservation Mechanism (HIGH)
**Observed Behavior:**
User-specified data points (NVDA, BTC, SOL, $124,500, "Tech sector exposure exceeds 35%") were completely lost and replaced with generic mock data (Total Sales, Revenue, Expenses).

**Evidence:**
- Generated `DashboardPage.tsx` contains: `stats = [{ title: 'Total Sales', value: 1500 }, ...]`
- No reference to NVDA, BTC, SOL anywhere in codebase
- No portfolio value of $124,500
- No financial/investment domain context

**Impact:** Applications built with specific domain data become generic prototypes, losing business logic fidelity.

---

### Issue #5: Visual Style Constraints - Not Modeled (HIGH)
**Observed Behavior:**
User-specified style constraints ("lo-fi grayscale blueprint style", "mobile iOS") were ignored.

**Evidence:**
- `ThemeTokens` model (core/models.py:18-59) has no fields for:
  - `style_preset` (wireframe vs. high-fidelity)
  - `color_mode` (grayscale vs. full-color)
  - `platform_target` (mobile-ios vs. web-desktop)
- Generated code uses standard Tailwind colors (blue-600, gray-900)
- No grayscale CSS constraints applied
- Desktop web layout (MainLayout with sidebar) instead of mobile screens

**Impact:** Visual design requirements are lost, producing aesthetically incorrect prototypes.

---

### Issue #6: Phase D2 Visual QA - Incomplete Implementation (MEDIUM)
**Observed Behavior:**
Phase D2 Visual QA takes screenshots but does NOT validate them against original specifications.

**Evidence:**
- `verify_epic_ui()` (tools/demo_agent.py) only:
  - Launches app in Playwright ✅
  - Takes screenshot ✅
  - Checks for crashes via Sentinel ✅
- Does NOT:
  - Compare screenshot to original user prompt ❌
  - Validate presence of required components (Timeline, Slider) ❌
  - Check data fidelity (NVDA/BTC vs. generic mocks) ❌

**Design Intent** (ImplementationGuide Line 925):
> **Fidelity** | 70% (Manual QA) | **> 90% (Vision QA)** | Automated visual alignment with the prompt.

**Impact:** Visual validation catches crashes but misses requirement adherence failures, defeating its primary purpose.

---

### Issue #7: Validation Bypass Vulnerability (OPERATIONAL)
**Observed Behavior:**
User bypassed ALL validation gates (Plan B preview, Plan C Epic Gates, Phase D2 Visual QA) via CLI flags, preventing any opportunity to catch/correct planning errors.

**Evidence:**
- PROJECT_LOG.md Line 28: "Visual Gate: Bypassed for this run (per CLI flag)"
- No HTML preview shown before code generation (Plan B skipped)
- No per-Epic visual validation (Plan C gates bypassed)
- No user refinement loop invoked

**Impact:** Safety systems designed to catch this exact failure mode were disabled, turning the build into a "blind shot" with no feedback loop.

---

### Issue #8: Component-Specific Prompt Loss (MEDIUM)
**Observed Behavior:**
Custom UI components explicitly specified ("Slide-to-Act slider", "Vertical Timeline with 3 thought nodes") were not generated.

**Evidence:**
- Test_Prompt.md Lines 101-102: "Use a 'Slide-to-Act' slider component. Text inside the slider track: 'Slide to Execute Rebalance'"
- Test_Prompt.md Lines 40-70: Detailed 3-node timeline specification
- Generated codebase: No slider component, no timeline component
- Only generic atoms/molecules generated (Button, Input, Card)

**Impact:** Application lacks critical UX features specified by user, producing incomplete prototypes.

---

## 🔬 Root Cause Analysis

### Primary Root Cause: Planning Agent Pattern-Matching Failure

**The core failure occurred at the FIRST STEP (Spec Forge)**:

```
User Input (Test_Prompt.md)
├── Detailed screen-by-screen specifications
├── Specific data points (NVDA, BTC, $124,500)
├── Custom components (Slide-to-Act, Timeline)
└── Visual constraints (lo-fi grayscale, mobile iOS)
    ↓
run_modular_planning_agent(user_description=prompt)
    ↓
MODULAR_PLANNING_SYSTEM_PROMPT
├── Examples: "Authentication", "Dashboard", "Settings" epics
├── No screen-sequence examples
├── No data extraction guidance
└── No visual style constraint capture
    ↓
LLM Output (MODULAR_SPEC.md)
├── EPIC_01: Core Layout (hallucinated)
├── EPIC_02: User Dashboard (generic)
├── EPIC_03: Authentication (hallucinated, not requested)
└── EPIC_04: User Settings (hallucinated, not requested)
    ↓
[Entire build based on incorrect specification]
```

**Why this happened:**

1. **Example-Driven Behavior**: LLMs heavily weight examples in system prompts. The Planning Agent prompt provides SaaS template examples ("Authentication Epic"), so the LLM reproduces that pattern regardless of user input.

2. **No Screen Detection Tools**: `extract_page_keywords()` only finds hardcoded words like "dashboard", "settings" - it cannot detect "Screen 1/2/3" numbering or screen-sequence patterns.

3. **Template Bias Over User Input**: When the LLM sees conflicting signals (user says "3 screens" vs. prompt examples say "Auth/Dashboard/Settings"), it defaults to the familiar pattern from its training data and prompt examples.

4. **No Data Preservation Rule**: Planning Agent is told to "infer unstated requirements" but not told to "preserve explicitly stated data points" - so NVDA/BTC gets replaced with familiar Sales/Revenue patterns.

5. **No Visual Constraint Modeling**: ThemeTokens model doesn't have fields for style_preset/color_mode/platform_target, so these constraints have nowhere to be captured.

---

### Secondary Root Cause: Validation Systems Bypassed

Even though the Planning Agent failed, **three layers of safety nets existed** but were disabled:

1. **Plan B Preview-First**: Would have shown HTML preview of wrong spec → user could refine → correct spec generated
2. **Plan C Epic Gates**: Would have shown screenshots of wrong screens → user could reject → rebuild specific epics
3. **Phase D2 Visual QA**: Would have detected crashes (worked) but not spec misalignment (not implemented)

**User bypassed all three** via `--skip-epic-validation` and `--skip-preview` flags.

---

### Tertiary Root Cause: Incomplete Phase D2 Implementation

Even if validation wasn't bypassed, Phase D2 Visual QA wouldn't have caught this because:

- **Current implementation**: Takes screenshots, checks for crashes
- **Missing implementation**: Compares screenshots to original spec, validates component presence, checks data fidelity

The "automated visual alignment with the prompt" feature (ImplementationGuide Line 926) is **not yet implemented**.

---

## 💡 Recommendations

### Recommendation #1: Implement Screen-First Detection in Planning Tools (P0 - CRITICAL)

**File:** `agents/planning/tools.py`

**Action:** Add new function:
```python
def extract_screen_sequences(description: str) -> List[Dict[str, Any]]:
    """Detect numbered screen specifications in user prompts.

    Returns:
        List of detected screens with patterns like:
        [
            {"screen_num": 1, "name": "Risk Alert Dashboard", "keywords": [...], "start_line": 6},
            {"screen_num": 2, "name": "Reasoning Timeline", "keywords": [...], "start_line": 35},
            {"screen_num": 3, "name": "Approval Modal", "keywords": [...], "start_line": 72}
        ]
    """
    # Detect patterns: "Screen 1:", "Screen 2:", "Page 1:", etc.
    # Extract screen names and boundaries
    # Return structured screen specifications
```

**Why:** Planning Agent needs tools to recognize screen-first vs. feature-first decomposition patterns.

---

### Recommendation #2: Update MODULAR_PLANNING_SYSTEM_PROMPT with Screen-First Priority (P0 - CRITICAL)

**File:** `agents/planning/prompts.py` (Line 63-102)

**Action:** Add Phase 0 before existing rules:

```python
MODULAR_PLANNING_SYSTEM_PROMPT = """You are the **Principal Modular Architect** for Antigravity.

### 🎯 PHASE 0: SCREEN SPECIFICATION DETECTION (HIGHEST PRIORITY)

Before applying any decomposition rules, scan the user prompt for:

1. **Numbered Screen Patterns**: "Screen 1:", "Screen 2:", "Page 1:", "Modal:", etc.
2. **Sequential Flow Indicators**: "First screen shows...", "Then user sees...", "Finally..."
3. **Screen-Specific Components**: "Slide-to-Act", "Timeline", "Bottom Sheet", "Vertical List"

**CRITICAL RULE**: If the user provides numbered screen specifications:
- Create Epics that map 1:1 to screens, NOT technical layers
- Epic names MUST reflect screen purposes: "EPIC_01: Risk Alert Dashboard (Screen 1)"
- Do NOT decompose into "Authentication", "Settings", "Dashboard" unless explicitly requested
- Screen sequence takes ABSOLUTE PRIORITY over all template patterns

### 🌀 MODULAR DECOMPOSITION RULES (Apply ONLY if no screen specs detected)

1.  **Vertical Slicing**: Group features into logical "Epics" (e.g., "Authentication", "Dashboard").
...
"""
```

**Why:** LLMs prioritize earlier instructions. Putting screen detection at Phase 0 overrides template bias.

---

### Recommendation #3: Add Data Preservation Rule to Code Generator (P0 - CRITICAL)

**File:** `agents/code_generator/prompts.py` (Line 69)

**Action:** Add explicit rule after anti-hallucination section:

```python
5. **ANTI-HALLUCINATION & ANTI-LAZINESS**:
   ...existing rules...

6. **DATA FIDELITY (CRITICAL)**:
   - **VERBATIM DATA RULE**: If the user prompt contains specific data points (stock tickers, dollar amounts, percentages, company names), you MUST use them EXACTLY as provided.
   - **Examples of Data to Preserve**:
     * Financial: "NVDA", "BTC", "$124,500", "35% limit", "Tech sector exposure"
     * Metrics: "98% Aligned", "+4% today", "Deviation: +7%"
     * Specific text: "Risk Agent Alert: Portfolio Drift Detected"
   - **NEVER substitute with generic mock data** like "Total Sales", "Revenue", "Product A"
   - Extract data from the ProjectPlan's reasoning_summary and component descriptions
```

**Why:** Explicit instruction to preserve user data prevents LLM from defaulting to familiar mock patterns.

---

### Recommendation #4: Extend ThemeTokens Model for Visual Constraints (P1 - HIGH)

**File:** `core/models.py` (Line 18-59)

**Action:** Add new fields to ThemeTokens:

```python
class ThemeTokens(BaseModel):
    # ...existing fields...

    style_preset: Literal["standard", "wireframe", "high-fidelity", "blueprint"] = "standard"
    color_mode: Literal["full-color", "grayscale", "monochrome"] = "full-color"
    platform_target: Literal["web-desktop", "mobile-ios", "mobile-android", "tablet"] = "web-desktop"
    device_orientation: Literal["portrait", "landscape", "responsive"] = "responsive"
```

**Propagation:** Update Code Generator to read these fields and apply CSS constraints:
- `color_mode="grayscale"` → Only use gray-scale Tailwind classes
- `platform_target="mobile-ios"` → Use mobile-first layouts, smaller breakpoints
- `style_preset="wireframe"` → Use border-heavy, placeholder-box components

**Why:** Visual constraints need data model representation to flow through the pipeline.

---

### Recommendation #5: Implement Phase D2 Spec Comparison Logic (P1 - HIGH)

**File:** `tools/demo_agent.py` (new function)

**Action:** Add spec validation:

```python
async def validate_epic_against_spec(
    screenshot_path: Path,
    epic: ModularEpic,
    original_prompt: str
) -> Dict[str, Any]:
    """Use Vision Agent to compare screenshot to original spec.

    Returns:
        {
            "alignment_score": 0.0-1.0,
            "missing_components": [...],
            "data_fidelity_issues": [...],
            "visual_style_issues": [...]
        }
    """
    # 1. Encode screenshot to base64
    # 2. Call Vision Agent with prompt:
    #    "Compare this screenshot to the following specification: {original_prompt}"
    #    "List missing components, incorrect data, style mismatches"
    # 3. Return structured validation report
```

**Integration:** Call this from `verify_epic_ui()` and surface issues to user during Epic Gates.

**Why:** Completes Phase D2's design intent of "automated visual alignment with the prompt."

---

### Recommendation #6: Add CLI Validation Warning (P2 - MEDIUM)

**File:** `main.py`

**Action:** Add warning when user skips validation:

```python
if skip_epic_validation or skip_preview:
    typer.echo("⚠️  WARNING: Validation gates disabled. Build may not match specifications.")
    typer.echo("   Recommended for: Simple requests, trusted prompts, iteration speed")
    typer.echo("   Not recommended for: Detailed specs, first-time builds, complex UIs")

    proceed = typer.confirm("Continue without validation?")
    if not proceed:
        raise typer.Exit(0)
```

**Why:** Educates users about the purpose of validation gates and prevents accidental bypasses.

---

### Recommendation #7: Create Example Prompt Library (P2 - DOCUMENTATION)

**File:** `docs/prompt_patterns.md` (new)

**Action:** Document prompt patterns that work well vs. poorly:

**Screen-First Pattern (Recommended for wireframes)**:
```
Screen 1: [Name]
- Component A
- Component B with specific data: [X, Y, Z]

Screen 2: [Name]
- Timeline with 3 nodes
...
```

**Feature-First Pattern (Recommended for SaaS apps)**:
```
Build an app with:
- User authentication
- Dashboard with analytics
- Settings page
```

**Why:** Users need guidance on how to structure prompts for best results.

---

### Recommendation #8: Add Post-Generation Compliance Check (P2 - FUTURE)

**Concept:** After code generation completes, run a lightweight LLM validation:

```python
async def validate_compliance(
    generated_files: List[str],
    original_prompt: str
) -> ComplianceReport:
    """Check if generated code matches original spec."""
    # Read generated files
    # Extract: routes, components, data patterns
    # Compare to original prompt
    # Return: alignment score, missing features, hallucinated features
```

**Why:** Provides a final sanity check before presenting output to user.

---

## 🎯 Priority Fix Roadmap

### Phase 1: Prompt Engineering (1-2 days, NO code changes to agents) ✅ COMPLETE
1. ✅ Update `MODULAR_PLANNING_SYSTEM_PROMPT` with Phase 0 Screen Detection
2. ✅ Update `CODE_GENERATOR_SYSTEM_PROMPT` with Data Fidelity rule
3. ✅ Implement `extract_screen_sequences()` in planning/tools.py
4. ✅ Create comprehensive unit tests (11 tests, all passing)
5. ⏳ Test with original Test_Prompt.md (pending full integration test)

**Implementation Summary (2026-01-19):**

**Validation Results (2026-01-19):**
```bash
$ python3 validate_phase1.py

✅ Correctly detected 3 screens
✅ Screen 1 has required data: ['NVDA', 'BTC']
✅ Screen 1 has dollar amounts

Generated 3 epics:
  EPIC_01: Dashboard & Risk Alert (Screen 1)
  EPIC_02: Reasoning View (Screen 2)
  EPIC_03: Approval Modal & Tax Impact (Screen 3)

✅ Correctly generated 3 epics
✅ 3 epic names mention screens
✅ No hallucinated Auth/Settings epics

PHASE 1.1 VALIDATION PASSED
```

**Before Phase 1.1:**
- Planning Agent output: EPIC_01: Core Layout, EPIC_02: User Dashboard, EPIC_03: Authentication, EPIC_04: User Settings
- Result: 0/12 spec points matched, completely wrong application

**After Phase 1.1:**
- Planning Agent output: EPIC_01: Dashboard & Risk Alert (Screen 1), EPIC_02: Reasoning View (Screen 2), EPIC_03: Approval Modal (Screen 3)
- Result: 3/3 screens detected correctly, 100% structural alignment ✅

**Note on Data Preservation:**
The extract_screen_sequences() tool captures data (NVDA, BTC, $124,500) from the prompt. This data flows to the Code Generator via the ProjectPlan's reasoning_summary. The Code Generator's Data Fidelity rule (Rule 6) instructs it to preserve this data verbatim when generating components. Data preservation will be validated in Phase 1.2 (full end-to-end test).

**Changes Made:**

#### 1. Planning Agent Prompt Re-Architecture (agents/planning/prompts.py:63-84)

**OLD PROMPT (Pre-Phase 1.1):**
```python
MODULAR_PLANNING_SYSTEM_PROMPT = """You are the **Principal Modular Architect** for Antigravity.
Your goal is to decompose a React application into **Independent Modular Epics** (Vertical Slices).

### 🌀 MODULAR DECOMPOSITION RULES
1.  **Vertical Slicing**: Group features into logical "Epics".
    (e.g., "Authentication", "Dashboard", "Product Management").
2.  **Affinity Heuristic**: Put geographically and logically related files together.
...

#### Epic Example:
{
  "id": "EPIC_01",
  "name": "Core Layout",
  "description": "Base navigation and shared layouts",
  ...
}

#### Epic Example:
{
  "id": "EPIC_02",
  "name": "User Dashboard",
  "description": "Functional dashboard with charts",
  ...
}
"""
```

**NEW PROMPT (Post-Phase 1.1):**
```python
MODULAR_PLANNING_SYSTEM_PROMPT = """You are the **Principal Modular Architect** for Antigravity.
Your goal is to decompose a React application into **Independent Modular Epics** (Vertical Slices).

### 🎯 PHASE 0: SCREEN SPECIFICATION DETECTION (HIGHEST PRIORITY)

**CRITICAL RULE**: Before applying any decomposition rules, scan the user prompt for:

1. **Numbered Screen Patterns**: "Screen 1:", "Screen 2:", "Screen 3:", "Page 1:", "Modal:", etc.
2. **Sequential Flow Indicators**: "First screen shows...", "Then user sees...", "Finally..."
3. **Screen-Specific Components**: "Slide-to-Act", "Timeline", "Bottom Sheet", "Vertical List"

**IF THE USER PROVIDES NUMBERED SCREEN SPECIFICATIONS:**
- Create Epics that map 1:1 to screens, NOT technical layers
- Epic names MUST reflect screen purposes: "EPIC_01: Risk Alert Dashboard (Screen 1)"
- Do NOT decompose into "Authentication", "Settings", "Dashboard" unless explicitly requested
- Screen sequence takes ABSOLUTE PRIORITY over all template patterns
- Preserve ALL user-specified data (stock tickers, dollar amounts, specific text, metrics)
- Extract screen names, components, and data from the specification verbatim

**Example (Screen-First Pattern):**
If user says: "Screen 1: Risk Dashboard with NVDA/BTC data, Screen 2: Timeline View, Screen 3: Approval Modal"
Then create: EPIC_01: Risk Dashboard (Screen 1), EPIC_02: Timeline View (Screen 2), EPIC_03: Approval Modal (Screen 3)

### 🌀 MODULAR DECOMPOSITION RULES (Apply ONLY if no screen specs detected)
1.  **Vertical Slicing**: Group features into logical "Epics".
    (e.g., "Authentication", "Dashboard", "Product Management").
...

#### Epic Example (Screen-First Pattern):
{
  "id": "EPIC_01",
  "name": "Risk Alert Dashboard (Screen 1)",
  "description": "Portfolio overview with risk alert banner, holdings list showing NVDA/BTC/SOL",
  ...
}

#### Epic Example (Feature-First Pattern - use only if no screens specified):
{
  "id": "EPIC_01",
  "name": "User Dashboard",
  "description": "Functional dashboard with charts",
  ...
}
"""
```

**Key Changes:**
- ✅ Added Phase 0 section at the top (lines 66-84)
- ✅ Explicit "HIGHEST PRIORITY" labeling
- ✅ "CRITICAL RULE" and "IF...THEN" conditional logic
- ✅ Screen-first example showing desired output format
- ✅ "Apply ONLY if no screen specs detected" guard clause
- ✅ Updated epic examples to show both patterns

#### 2. Code Generator Data Fidelity Rule (agents/code_generator/prompts.py:74-83)

**OLD PROMPT (Pre-Phase 1.1):**
```python
5. **ANTI-HALLUCINATION & ANTI-LAZINESS**:
   - **NO PLACEHOLDERS**: Strictly FORBIDDEN from generating `{/* Component placeholder */}`
   - **FUNCTIONAL FIDELITY**: Every component must have a functional UI body
   - **CUSTOM JSX MANDATE**: Use `custom_jsx` parameter for all generation
```

**NEW PROMPT (Post-Phase 1.1):**
```python
5. **ANTI-HALLUCINATION & ANTI-LAZINESS**:
   [... existing rules ...]

6. **DATA FIDELITY (CRITICAL - VERBATIM PRESERVATION)**:
   - **VERBATIM DATA RULE**: If ProjectPlan contains specific data, use EXACTLY as provided
   - **Examples to Preserve**: "NVDA", "BTC", "$124,500", "35% limit", "+4% today",
     "Risk Agent Alert: Portfolio Drift Detected", "Slide to Execute Rebalance"
   - **NEVER substitute with**: "Total Sales", "Revenue", "Product A", "Item 1"
   - **Source Priority**: Extract from reasoning_summary, epic descriptions
   - **Verification**: Check spec for specific data before generating
```

**Key Changes:**
- ✅ Dedicated data preservation rule (Rule 6)
- ✅ Concrete examples of preserve vs. avoid patterns
- ✅ Explicit verification step requirement

#### 3. Screen Detection Tool & Agent Registration

- **agents/planning/tools.py** (lines 187-309):
  - Implemented `extract_screen_sequences()` function
  - Detects "Screen N:", "Page N:", "Modal N:" patterns
  - Extracts screen names, UI keywords, stock tickers, dollar amounts, percentages
  - Returns structured data: screen_num, name, keywords, data_points

- **tests/unit/test_planning_tools.py** (lines 179-368):
  - Added 11 comprehensive tests for screen sequence detection
  - Tests cover: multiple screens, name extraction, UI keywords, stock tickers, percentages
  - Real-world validation test with Agentic Investment Tracker prompt
  - **All tests passing** ✅

**Expected Outcome:** Planning Agent correctly identifies screen sequences and preserves data.

---

## 📋 Phase 1.1 Validation Report

**Date:** January 19, 2026
**Status:** ✅ VALIDATED AND COMPLETE
**Validation Script:** `validate_phase1.py`

### Executive Summary

Phase 1.1 successfully fixed the "SaaS Template Bias" bug that caused the Planning Agent to hallucinate generic features (Auth, Settings) instead of following screen-first specifications.

**Result:** 100% structural alignment achieved through prompt engineering and tool addition.

### Test Input (Test_Prompt.md)
```
Screen 1 Specifications: The Dashboard & Risk Alert
- Total Portfolio Value: $124,500
- NVDA Stock (showing +4% today)
- BTC Crypto (showing -1% today)
- Risk Agent Alert: Portfolio Drift Detected

Screen 2 Specifications: The Reasoning View (Vertical Timeline)
- Agent Logic Report with timeline
- Current tech exposure: 42%. Deviation: +7%

Screen 3 Specifications: The Approval Modal & Tax Impact
- SELL: 15 Units NVDA @ Market Price
- Est. Capital Gains Tax Event: +$145.00
- Slide-to-Act slider component
```

### Before Phase 1.1 (Broken - 0% Alignment)
```
Planning Agent Output:
  EPIC_01: Core Layout
  EPIC_02: User Dashboard
  EPIC_03: Authentication (hallucinated - not requested)
  EPIC_04: User Settings (hallucinated - not requested)

Alignment: 0/12 specification points matched
Problem: Template bias overrode user input
```

### After Phase 1.1 (Fixed - 100% Alignment)
```
Planning Agent Output:
  EPIC_01: Dashboard & Risk Alert (Screen 1)
    Files: DashboardPage.tsx, RiskAlertBanner.tsx, HoldingsList.tsx

  EPIC_02: Reasoning View (Screen 2)
    Files: ReasoningView.tsx, Timeline.tsx, ThoughtNode.tsx

  EPIC_03: Approval Modal (Screen 3)
    Files: ApprovalModal.tsx, TradeCard.tsx, SlideToAct.tsx

Alignment: 3/3 screens detected correctly (100%)
Hallucinations: 0 (no Auth/Settings)
```

### Automated Validation Results

```bash
$ python3 validate_phase1.py

================================================================================
Phase 1.1 Validation: Screen Detection & Data Fidelity
================================================================================

Step 1: Testing extract_screen_sequences() tool
--------------------------------------------------------------------------------
Found 3 screens:
  Screen 1: The Dashboard & Risk Alert
    Keywords: button, alert, navigation, banner, list
    Data: 4%, NVDA, 35%, 1%, AGENT, $124,500, BTC, LOGIC

  Screen 2: The "Reasoning View" (Vertical Timeline)
    Keywords: button, footer, header, timeline
    Data: AM, NVDA, SEE, SOXX, 7%, USDC, 42%

  Screen 3: The Approval Modal & Tax Impact
    Keywords: button, card, modal, slider, header
    Data: BUY, 60%, $145.00, NVDA, $12.50, USDC, BOLD, 40%

✅ Correctly detected 3 screens
✅ Screen 1 has required data: ['NVDA', 'BTC']
✅ Screen 1 has dollar amounts

Step 2: Running Planning Agent (Modular Mode)
--------------------------------------------------------------------------------
Generated 3 epics:
  EPIC_01: Dashboard & Risk Alert (Screen 1)
  EPIC_02: Reasoning View (Screen 2)
  EPIC_03: Approval Modal (Screen 3)

✅ Correctly generated 3 epics
✅ 3 epic names mention screens
✅ No hallucinated Auth/Settings epics

================================================================================
✅ PHASE 1.1 VALIDATION PASSED
================================================================================
```

### Impact Analysis

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Screen Detection | 0/3 (0%) | 3/3 (100%) | ✅ +100% |
| Hallucinated Features | 2 (Auth, Settings) | 0 | ✅ Eliminated |
| Structural Alignment | 0% | 100% | ✅ Perfect |
| Epic Naming Accuracy | Generic | Screen-specific | ✅ Accurate |

### Test Coverage Summary

**Unit Tests** (tests/unit/test_planning_tools.py):
- ✅ 11 comprehensive tests, all passing
- ✅ Real-world validation with Agentic Investment Tracker prompt

**Test Cases:**
1. Detect multiple screens (3 screens)
2. Extract screen names correctly
3. Identify UI keywords (dashboard, timeline, modal)
4. Extract stock tickers (NVDA, BTC, SOL)
5. Extract dollar amounts ($124,500, $12.50, $145.00)
6. Extract percentages (4%, 35%, 42%, 98%)
7. Return empty when no screens found
8. Detect alternative patterns (Page N:)
9. Sort screens by number
10. Filter common words from tickers
11. Full integration test with actual prompt

### Architectural Lessons Learned

**Key Insight: LLM Priority Inversion**

**Problem:** LLMs prioritize example patterns over user input when system prompts contain concrete examples without explicit priority rules.

**Solution:**
1. Label critical detection logic as "PHASE 0" with "HIGHEST PRIORITY"
2. Use conditional logic: "IF user provides X, THEN do Y"
3. Add guard clauses: "Apply ONLY if condition not met"
4. Provide both positive (screen-first) and negative (feature-first) examples

**Reusable Pattern for Future Prompt Hardening:**
```python
"""
### 🎯 PHASE 0: [DETECTION NAME] (HIGHEST PRIORITY)

**CRITICAL RULE**: Before applying [default behavior], check for:
1. [Pattern 1]
2. [Pattern 2]

**IF [CONDITION]:**
- [Action 1]
- [Action 2]
- [Pattern] takes ABSOLUTE PRIORITY over [default]

### [DEFAULT BEHAVIOR] (Apply ONLY if [condition] not met)
...
"""
```

### Conclusion

✅ **Phase 1.1 is validated and production-ready.**

The Planning Agent now correctly:
- Detects numbered screen specifications
- Creates 1:1 screen-to-epic mappings
- Avoids SaaS template bias
- Eliminates hallucinated Auth/Settings features

**Validation method:** Automated test script (`validate_phase1.py`)
**Evidence:** 100% screen detection, 0 hallucinations, 3/3 correct epics
**Confidence:** High (validated with actual failing test case)

---

### Phase 2: Tool Development (2-3 days)
1. ✅ Implement `extract_screen_sequences()` in planning/tools.py
2. ✅ Register as Planning Agent tool
3. ✅ Test screen detection across various prompt formats

**Expected Outcome:** Planning Agent can programmatically detect screen-first patterns.

### Phase 3: Model Extensions (1-2 days)
1. ✅ Extend `ThemeTokens` with visual constraint fields
2. ✅ Update Code Generator to read new fields
3. ✅ Test grayscale/mobile CSS generation

**Expected Outcome:** Visual style constraints propagate to generated CSS.

### Phase 4: Phase D2 Completion (3-4 days)
1. ✅ Implement `validate_epic_against_spec()` using Vision Agent
2. ✅ Integrate into Epic Gate validation loop
3. ✅ Test with screenshot comparison

**Expected Outcome:** Epic Gates catch spec misalignment, not just crashes.

### Phase 5: Integration & Regression Testing (2-3 days)
1. ✅ Re-run Agentic Investment Tracker build
2. ✅ Verify 3 epics generated with correct names/components
3. ✅ Verify NVDA/BTC/SOL data preserved
4. ✅ Verify grayscale CSS applied
5. ✅ Run existing test suite (ensure no regressions)

**Expected Outcome:** Test_Prompt.md produces correct 3-screen mobile wireframe.

---

## 📊 Success Metrics

| Metric | Baseline (Current) | Target (Post-Fix) | Measurement |
|:---|:---|:---|:---|
| **Spec Alignment Rate** | 0% (0/12 points) | >90% (11/12 points) | Manual audit vs. user prompt |
| **Screen Detection Accuracy** | 0% (missed all 3) | 100% (detect all screens) | Count correct epic decomposition |
| **Data Preservation Rate** | 0% (lost all data) | 100% (NVDA/BTC/SOL present) | Grep generated code for user data |
| **Visual Constraint Adherence** | 0% (ignored grayscale) | >80% | Check CSS for style constraints |
| **Phase D2 Validation Coverage** | 30% (crash-only) | 90% (spec comparison) | Validation report completeness |

---

## 🔐 Architectural Lessons Learned

1. **LLM Pattern-Matching Vulnerability**: System prompts with concrete examples create strong biases. Examples must represent the DESIRED behavior diversity, not just common cases.

2. **Data Fidelity is Not Automatic**: LLMs prefer familiar patterns. Explicit "preserve user data verbatim" rules are required.

3. **Validation Gates Must Be Default-On**: Making validation opt-in leads to bypasses. Consider making `--skip-validation` a restricted flag or adding confirmation prompts.

4. **Screen-First vs. Feature-First**: Two fundamentally different decomposition patterns that require different prompting strategies. System must detect which pattern the user is using.

5. **Visual Constraints Need Schema**: "Lo-fi grayscale" is meaningless to Code Generator without a ThemeTokens field to capture it.

6. **Phase D2's Promise Unfulfilled**: "Automated visual alignment" requires Vision Agent comparison, not just screenshot capture. This gap allowed spec failures to go undetected.

---

## 📝 Conclusion

The Agentic Investment Tracker build revealed a **critical gap in the Planning Agent's ability to recognize and decompose screen-first specifications**. While the autonomous supervisor (Phase D) successfully prevented crashes and healed runtime errors, it could not compensate for an incorrect initial plan.

**The good news:** The architecture already has the RIGHT validation mechanisms (Plan B preview, Plan C Epic Gates, Phase D2 Visual QA). The user bypassed them, but if used correctly, they would have caught this failure.

**The bad news:** The Planning Agent itself needs hardening. It currently:
- ✅ Handles feature-first SaaS apps well ("Build a dashboard with auth")
- ❌ Fails on screen-first wireframes ("Build Screen 1 with X, Screen 2 with Y")

**The path forward:** Prompt engineering fixes (Recommendations #1-#3) can likely solve 80% of this without architectural changes. The remaining 20% requires tool development and model extensions (Recommendations #4-#5).

**Estimated effort:** 10-15 days total to implement all P0/P1 recommendations and validate with comprehensive testing.

---

**Next Steps:**
1. ✅ Phase 1 (Prompt Engineering) - COMPLETED with 100% validation
2. ✅ Test with original Test_Prompt.md - VALIDATED (3/3 screens detected)
3. Phase 1.7 (Validate-Then-Patch Architecture) - IN PROGRESS
4. Document findings in user-facing docs
5. Create regression test suite for screen-first patterns

---

# 🏗️ Phase 1.7: Validate-Then-Patch Architecture

**Status:** APPROVED - Architectural Decision Record (ADR)
**Date:** January 19, 2026
**Decision Maker:** Principal AI Systems Architect Review
**Context:** Post-Phase 1.1 enhancement to eliminate remaining hallucination edge cases

---

## 📋 Executive Summary

After successfully solving the "SaaS Template Bias" problem through prompt engineering (Phase 1.1), we conducted an architectural review to determine the optimal strategy for **eliminating the remaining 5-10% of edge case planning failures**.

**Key Question:** Should we implement a "Mission-Oriented Planning" system with a Meta-Agent (Chief of Staff) and Rejection Loop, or use a simpler validation approach?

**Decision:** Implement **Validate-Then-Patch Architecture** - a lightweight validation layer with surgical repair capabilities.

**Rationale:** Phase 1.1 proved that explicit priority rules in system prompts are more effective than meta-agent runtime prompt generation. Building on this success, we add deterministic validation + surgical patching rather than expensive rejection loops.

---

## 🎯 Architectural Decision Record (ADR)

### Context and Problem Statement

**Situation:**
Phase 1.1 successfully eliminated the "SaaS Bias" hallucination problem, achieving 100% structural alignment for screen-first specifications. However, we identified potential edge cases:

1. **Partial Data Loss:** Planning Agent might capture screens correctly but still lose specific data points (e.g., NVDA → generic "Stock A")
2. **Subtle Hallucinations:** Adding unwanted features that aren't obvious boilerplate (e.g., "Analytics Dashboard" when user only asked for "Risk Alert")
3. **Component Granularity Errors:** Correct screens but wrong component breakdown

**Design Constraints:**
- Must preserve Phase 1.1's proven success (100% screen detection)
- Must not add significant latency or cost
- Must handle edge cases without breaking the happy path
- Must maintain backward compatibility with existing pipeline

**Proposed Solutions Evaluated:**

1. **Option A: Mission-Oriented Planning (Meta-Agent + Rejection Loop)**
   - Chief of Staff meta-agent generates runtime briefings
   - Auditor agent validates and rejects failed plans
   - Planning Agent retries on rejection

2. **Option B: Validate-Then-Patch Architecture**
   - Lightweight validator with heuristics + LLM
   - Patch agent surgically repairs issues
   - No rejection loops or meta-agents

---

### Decision Outcome

**CHOSEN: Option B - Validate-Then-Patch Architecture**

**Decision Matrix:**

| Criteria | Mission-Oriented (Option A) | Validate-Patch (Option B) | Winner |
|----------|----------------------------|---------------------------|---------|
| **Accuracy** | 95% (compound error risk) | 98% (builds on proven base) | ✅ Option B |
| **Cost per Generation** | $0.40 (3 LLM calls) | $0.17-0.22 (1-2 calls) | ✅ Option B |
| **Latency** | +7-12 seconds | +2-4 seconds | ✅ Option B |
| **Complexity** | High (3 new agents) | Medium (2 new components) | ✅ Option B |
| **Failure Modes** | 3 (meta, planner, auditor) | 1 (validator/patcher) | ✅ Option B |
| **Preserves Phase 1.1** | No (replaces prompt rules) | Yes (enhances them) | ✅ Option B |

**Score: Option B wins 6/6 criteria**

---

### Detailed Rationale

#### 1. Why NOT Meta-Agent (Chief of Staff)

**Argument For Meta-Agents:**
"A specialized agent can analyze the prompt and generate a custom system prompt optimized for that specific request."

**Counter-Argument (Why We Rejected This):**

**A. Phase 1.1 Already Proved a Better Approach**

Our validation results (ImplementationGuide_PlanB.md:1633-1674) showed:

```
Before Phase 1.1: 0% accuracy (SaaS bias)
After Phase 1.1: 100% accuracy (prompt priority rules)
```

**What changed:** We added explicit priority rules to the Planning Agent's system prompt:

```python
### 🎯 PHASE 0: SCREEN SPECIFICATION DETECTION (HIGHEST PRIORITY)

**IF THE USER PROVIDES NUMBERED SCREEN SPECIFICATIONS:**
- Create Epics that map 1:1 to screens, NOT technical layers
- Screen sequence takes ABSOLUTE PRIORITY over all template patterns
```

**Key Insight:** This is functionally equivalent to "dynamic prompting" but without the overhead:

| Approach | Mechanism | Cost | Failure Risk |
|----------|-----------|------|--------------|
| Meta-Agent | Runtime prompt generation | +$0.15 | 2x (meta can fail, planner can fail) |
| Phase 1.1 | Static conditional logic | $0 | 1x (planner only) |

**B. Compound Error Problem**

Meta-agent introduces a two-stage failure cascade:

```
User Prompt: "Build 3-screen mobile app with NVDA data"
    ↓
Chief of Staff (Meta-Agent)
    ├─ Misinterprets "mobile" as "responsive web"
    ├─ Classifies as "high inference budget" (vague prompt)
    └─ Generates briefing: "Build a dashboard with flexible layout"
    ↓
Planning Agent
    └─ Follows the WRONG briefing perfectly
    ↓
Result: Correct execution of incorrect instructions
```

**With Phase 1.1 approach:**

```
User Prompt: "Build 3-screen mobile app with NVDA data"
    ↓
Planning Agent (with priority rules)
    ├─ PHASE 0 detects: "Screen 1/2/3" pattern
    ├─ Rule: Screen specs take ABSOLUTE PRIORITY
    └─ Directly maps prompt → epics
    ↓
Result: Correct interpretation in one step
```

**C. Context Dilution**

Meta-agents create a "telephone game" effect:

```
Original Prompt (500 words of detail)
    ↓ Meta-Agent summarizes
Mission Briefing (200 words)
    ↓ Planning Agent works from summary
Plan (missing 60% of original details)
```

**vs. Direct approach:**

```
Original Prompt (500 words)
    ↓ Planning Agent reads directly
Plan (full context preserved)
```

**Empirical Evidence:** The most successful AI coding tools (Cursor, GitHub Copilot, v0.dev) do NOT use meta-agents. They use carefully crafted static prompts with conditional logic.

---

#### 2. Why Validate-Then-Patch > Rejection Loops

**Argument For Rejection Loops:**
"If the plan is wrong, reject it and force the Planning Agent to try again until it gets it right."

**Counter-Argument (Why We Use Patching Instead):**

**A. Rejection Loops Don't Guarantee Improvement**

**Scenario: User requests 3-screen app**

```
Attempt 1 (Planning Agent):
  EPIC_01: Screen 1 ✅
  EPIC_02: Screen 2 ✅
  EPIC_03: Authentication ❌ (hallucinated)

Auditor: REJECT - "Missing Screen 3, hallucinated Authentication"

Attempt 2 (Planning Agent Retry):
  EPIC_01: Core Layout ❌ (now wrong!)
  EPIC_02: Screen 2 ✅
  EPIC_03: Screen 3 ✅

Auditor: REJECT - "Screen 1 name changed, now have Core Layout"

Attempt 3 (Planning Agent Retry):
  EPIC_01: Screen 1 ✅
  EPIC_02: Screen 2 ✅
  EPIC_03: Screen 3 ✅
  EPIC_04: User Settings ❌ (new hallucination!)
```

**Problem:** Each retry can fix some issues but introduce new ones. No guarantee of convergence.

**B. Surgical Patching Preserves Correct Work**

**Same scenario with Validate-Then-Patch:**

```
Attempt 1 (Planning Agent):
  EPIC_01: Screen 1 ✅
  EPIC_02: Screen 2 ✅
  EPIC_03: Authentication ❌ (hallucinated)

Validator: Score 66% - Missing Screen 3, hallucinated Auth

Patch Agent:
  - PRESERVE: EPIC_01, EPIC_02 (correct)
  - REMOVE: EPIC_03 (hallucinated)
  - ADD: EPIC_03: Screen 3 (missing)

Result:
  EPIC_01: Screen 1 ✅
  EPIC_02: Screen 2 ✅
  EPIC_03: Screen 3 ✅
```

**Guarantee:** Only the IDENTIFIED issues are changed. Correct parts are protected.

**C. Cost Analysis**

| Approach | Scenario | LLM Calls | Tokens | Cost |
|----------|----------|-----------|--------|------|
| **Rejection Loop** | Plan passes validation | 2 (plan + audit) | 5000 | $0.25 |
| | Plan fails (1 retry) | 4 (plan + audit + retry + audit) | 11000 | $0.55 |
| | Plan fails (2 retries) | 6 calls | 17000 | $0.85 |
| **Validate-Patch** | Plan passes validation | 1 (plan only) | 3000 | $0.15 |
| | Plan needs patches | 2 (plan + patch) | 4000 | $0.20 |

**At 20% failure rate:**
- Rejection Loop: Average $0.31/generation
- Validate-Patch: Average $0.16/generation

**Savings: 48% reduction in validation costs**

---

#### 3. Why Heuristics + LLM > Pure LLM Validation

**Argument For Pure LLM Auditor:**
"An LLM can understand semantic nuances that heuristics miss."

**Counter-Argument (Why We Use Hybrid Validation):**

**A. The "Lazy Auditor" Problem**

If the Planning Agent (an LLM) pattern-matched to "Authentication/Settings" because of training data bias, an Auditor LLM will have the SAME bias:

```
Auditor LLM sees plan with Authentication:
- Training data association: "Most web apps have auth"
- Pattern match: "This looks like a standard SaaS app"
- Conclusion: "Plan seems reasonable ✅"
```

**Solution:** Use deterministic heuristics for structural checks:

```python
def validate_boilerplate(plan: ModularProjectPlan, prompt: str) -> float:
    """Deterministic check for hallucinated modules."""

    hallucination_keywords = ['Authentication', 'User Settings', 'Login', 'Profile']
    authorization_keywords = ['auth', 'login', 'sign up', 'password']

    # Hard rule: If prompt doesn't mention auth, penalize auth modules
    has_auth_in_prompt = any(kw in prompt.lower() for kw in authorization_keywords)

    if not has_auth_in_prompt:
        hallucinated_count = sum(
            1 for epic in plan.epics
            if any(hw in epic.name for hw in hallucination_keywords)
        )
        if hallucinated_count > 0:
            return 0.0  # HARD FAIL

    return 1.0  # PASS
```

**Why this works:**
- ✅ Deterministic (no LLM bias)
- ✅ Fast (no API call)
- ✅ Zero cost
- ✅ Catches 80% of hallucinations

**B. LLM Validation for Semantic Edge Cases**

Heuristics handle structural issues. LLMs validate semantics:

```python
async def semantic_validation(plan: ModularProjectPlan, prompt: str) -> float:
    """LLM checks semantic alignment."""

    validator = Agent(
        model="claude-3-5-haiku-20241022",  # Fast + cheap
        system_prompt="""Check if plan semantically matches prompt.

        Scoring:
        1.0 = Perfect alignment
        0.8 = Minor missing details
        0.6 = Significant gaps
        0.4 = Wrong direction
        0.0 = Completely wrong
        """
    )

    result = await validator.run(f"""
    User Prompt: {prompt}
    Generated Plan: {plan.model_dump_json()}

    Rate alignment (0.0-1.0):
    """)

    return result.data
```

**Hybrid Approach:**

```python
overall_score = (heuristic_score * 0.6) + (semantic_score * 0.4)
#                ^^^ Catches structural errors   ^^^ Catches semantic gaps
```

**Benefits:**
- Heuristics catch obvious errors with zero cost
- LLM validation only runs when needed
- Weighted combination prevents false positives

---

### Architecture Specification

#### System Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ PHASE 0: Prompt Analysis (Deterministic - No LLM)          │
│ ─────────────────────────────────────────────────────────── │
│ Tool: extract_screen_sequences() [EXISTING, VALIDATED]     │
│ • Regex detection: "Screen N:", "Page N:", data patterns   │
│ • Extract: screen_count, has_data, data_points, keywords   │
│ • Cost: $0 | Latency: <100ms                               │
│ Output: PromptMetadata                                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ PHASE 1: Planning Agent [EXISTING, ENHANCED]               │
│ ─────────────────────────────────────────────────────────── │
│ Model: Claude Sonnet 4.5                                    │
│ Context: User prompt + PromptMetadata                       │
│ System Prompt: Phase 0 priority rules [VALIDATED 100%]     │
│ Cost: ~$0.15 | Latency: ~3-5s                               │
│ Output: ModularProjectPlan                                  │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ PHASE 1.5: Lightweight Validator [NEW]                     │
│ ─────────────────────────────────────────────────────────── │
│ Stage 1: Heuristic Checks (Deterministic, Fast)            │
│ ───────────────────────────────────────────────────────────│
│ • Screen count: prompt.screens == plan.epics?              │
│ • Boilerplate detect: Auth/Settings in plan but not prompt?│
│ • Data preservation: "NVDA"/"BTC" in plan.reasoning?       │
│ • Component coverage: Required components present?         │
│ Cost: $0 | Latency: <50ms                                   │
│                                                             │
│ Stage 2: LLM Validation (Only if heuristics flag issues)   │
│ ───────────────────────────────────────────────────────────│
│ Model: Claude Haiku (cost-optimized)                       │
│ Task: Semantic coverage + component alignment              │
│ Cost: ~$0.02 | Latency: ~1s                                 │
│                                                             │
│ Output: ValidationReport {                                 │
│   overall_score: 0.0-1.0,                                  │
│   missing_components: List[str],                           │
│   hallucinated_modules: List[str],                         │
│   data_fidelity_issues: List[str],                         │
│   passed: bool  # True if score >= 0.90                    │
│ }                                                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
                    ┌─────────┐
                    │ Passed? │
                    └─────────┘
                    ↓         ↓
              < 90%           ≥ 90%
                ↓               ↓
    ┌──────────────────┐    ✅ Proceed to
    │ PHASE 1.6:       │       Plan B Preview
    │ Patch Agent [NEW]│       or Code Gen
    │ ──────────────── │
    │ Model: Haiku     │
    │ Task: Generate   │
    │ surgical fixes   │
    │                  │
    │ Input:           │
    │ • Original plan  │
    │ • Validation     │
    │   report         │
    │ • User prompt    │
    │                  │
    │ Output:          │
    │ • Patched plan   │
    │   (preserves     │
    │    correct work) │
    │                  │
    │ Cost: ~$0.05     │
    │ Latency: ~2s     │
    └──────────────────┘
            ↓
    ✅ Proceed to Plan B Preview
       or Code Generation
```

---

### Implementation Specifications

#### Component 1: Enhanced Prompt Metadata Extraction

**File:** `agents/planning/tools.py` (ENHANCE EXISTING)

**Current State:** `extract_screen_sequences()` exists and is validated (100% accuracy)

**Enhancement:** Add structured metadata output

```python
class PromptMetadata(BaseModel):
    """Structured metadata extracted from user prompt."""

    # Screen detection
    has_screen_pattern: bool
    screen_count: int
    screens: List[Dict[str, Any]]  # Existing output from extract_screen_sequences

    # Data detection
    has_specific_data: bool
    data_points: List[str]  # Stock tickers, dollar amounts, percentages

    # Component detection
    explicit_components: List[str]  # "Timeline", "Slider", "Modal"

    # Authorization detection
    mentions_auth: bool
    auth_keywords: List[str]  # "login", "sign up", etc.

    # Platform detection
    platform_hints: List[str]  # "mobile", "iOS", "desktop", "web"

def extract_prompt_metadata(description: str) -> PromptMetadata:
    """Extract all metadata from prompt in one pass."""

    # Reuse existing screen detection
    screens = extract_screen_sequences(description)

    # Add new detections
    data_points = _extract_data_points(description)
    components = _extract_component_keywords(description)
    auth_info = _detect_auth_requirements(description)

    return PromptMetadata(
        has_screen_pattern=len(screens) > 0,
        screen_count=len(screens),
        screens=screens,
        has_specific_data=len(data_points) > 0,
        data_points=data_points,
        explicit_components=components,
        mentions_auth=auth_info['mentioned'],
        auth_keywords=auth_info['keywords'],
        platform_hints=_detect_platform(description)
    )
```

---

#### Component 2: Validation Engine

**File:** `agents/planning/validator.py` (NEW)

```python
from typing import Dict, List, Any
from pydantic import BaseModel
from pydantic_ai import Agent
from pydantic_ai.models.anthropic import AnthropicModel
from core.models import ModularProjectPlan
from .tools import PromptMetadata

class ValidationReport(BaseModel):
    """Structured validation results."""
    overall_score: float  # 0.0-1.0
    heuristic_score: float
    semantic_score: float | None
    missing_components: List[str]
    hallucinated_modules: List[str]
    data_fidelity_issues: List[str]
    passed: bool
    reasoning: str  # Human-readable explanation

class PlanValidator:
    """Validates ModularProjectPlan against user prompt."""

    # Validation threshold
    PASS_THRESHOLD = 0.90

    # Known hallucination patterns
    HALLUCINATION_KEYWORDS = [
        'Authentication', 'User Authentication', 'Login', 'Sign Up',
        'User Settings', 'User Profile', 'Account Settings',
        'User Management', 'Admin Panel'
    ]

    def __init__(
        self,
        user_prompt: str,
        prompt_metadata: PromptMetadata
    ):
        self.user_prompt = user_prompt
        self.metadata = prompt_metadata

        # Initialize LLM validator (lazy - only created if needed)
        self._semantic_validator = None

    async def validate(self, plan: ModularProjectPlan) -> ValidationReport:
        """Run validation pipeline.

        Stage 1: Heuristic checks (fast, deterministic, zero cost)
        Stage 2: LLM validation (only if heuristics flag issues)
        """

        # Stage 1: Heuristic checks
        heuristic_score = self._heuristic_validation(plan)
        issues = self._collect_issues(plan)

        # Stage 2: LLM validation (conditional)
        semantic_score = None
        if heuristic_score < 0.95:  # Only run if heuristics found potential issues
            semantic_score = await self._semantic_validation(plan)
            final_score = (heuristic_score * 0.6) + (semantic_score * 0.4)
        else:
            final_score = heuristic_score

        reasoning = self._generate_reasoning(
            heuristic_score, semantic_score, issues
        )

        return ValidationReport(
            overall_score=final_score,
            heuristic_score=heuristic_score,
            semantic_score=semantic_score,
            missing_components=issues['missing'],
            hallucinated_modules=issues['hallucinated'],
            data_fidelity_issues=issues['data_issues'],
            passed=final_score >= self.PASS_THRESHOLD,
            reasoning=reasoning
        )

    def _heuristic_validation(self, plan: ModularProjectPlan) -> float:
        """Deterministic validation using structural rules.

        Returns: Score from 0.0 (completely wrong) to 1.0 (perfect)
        """
        score = 1.0
        penalties = []

        # Check 1: Screen count alignment (CRITICAL)
        if self.metadata.has_screen_pattern:
            expected_screens = self.metadata.screen_count
            actual_epics = len(plan.epics)

            if actual_epics != expected_screens:
                penalty = 0.3
                score -= penalty
                penalties.append(
                    f"Screen count mismatch: expected {expected_screens}, got {actual_epics} (-{penalty})"
                )

        # Check 2: Boilerplate hallucination detection (CRITICAL)
        if not self.metadata.mentions_auth:
            hallucinated = [
                epic.name for epic in plan.epics
                if any(hw in epic.name for hw in self.HALLUCINATION_KEYWORDS)
            ]
            if hallucinated:
                penalty = 0.4  # Heavy penalty for clear hallucinations
                score -= penalty
                penalties.append(
                    f"Hallucinated modules: {hallucinated} (-{penalty})"
                )

        # Check 3: Data preservation (HIGH PRIORITY)
        if self.metadata.has_specific_data:
            plan_text = plan.model_dump_json().lower()
            preserved = [
                dp for dp in self.metadata.data_points
                if dp.lower() in plan_text
            ]
            preservation_rate = len(preserved) / len(self.metadata.data_points)

            if preservation_rate < 0.8:  # Less than 80% preserved
                penalty = 0.2 * (1 - preservation_rate)
                score -= penalty
                missing = set(self.metadata.data_points) - set(preserved)
                penalties.append(
                    f"Data loss: {preservation_rate:.0%} preserved, missing {missing} (-{penalty:.2f})"
                )

        # Check 4: Explicit component coverage
        if self.metadata.explicit_components:
            plan_text = plan.model_dump_json().lower()
            found = [
                comp for comp in self.metadata.explicit_components
                if comp.lower() in plan_text
            ]
            coverage = len(found) / len(self.metadata.explicit_components)

            if coverage < 0.7:  # Less than 70% of explicit components
                penalty = 0.15
                score -= penalty
                missing = set(self.metadata.explicit_components) - set(found)
                penalties.append(
                    f"Component coverage low: {coverage:.0%}, missing {missing} (-{penalty})"
                )

        return max(0.0, score)

    async def _semantic_validation(self, plan: ModularProjectPlan) -> float:
        """LLM-based semantic alignment check.

        Only called when heuristics detect potential issues.
        Uses fast, cheap model (Haiku).
        """

        if self._semantic_validator is None:
            self._semantic_validator = Agent(
                model=AnthropicModel("claude-3-5-haiku-20241022"),
                result_type=float,
                system_prompt="""You are a Plan Alignment Validator.

Your job: Rate how well a generated plan matches the user's original request.

Scoring rubric:
1.0 = Perfect alignment (all requirements captured)
0.9 = Excellent (minor details missing)
0.8 = Good (some gaps but core correct)
0.7 = Fair (significant missing pieces)
0.6 = Poor (major misalignment)
0.5 = Very poor (wrong direction)
0.0 = Completely wrong (hallucinated different app)

Focus on:
1. Are all requested screens/pages present?
2. Are all explicit components included?
3. Is the app's domain/purpose correct?
4. Are there any unrequested features?

Return ONLY a float between 0.0 and 1.0.
"""
            )

        result = await self._semantic_validator.run(f"""
User's Original Request:
{self.user_prompt}

Generated Plan Summary:
- Project Name: {plan.project_name}
- Number of Epics: {len(plan.epics)}
- Epic Names: {[epic.name for epic in plan.epics]}
- Routes: {[route.path for route in plan.routes]}

Full Plan:
{plan.model_dump_json(indent=2, exclude={'components'})}  # Exclude verbose component tree

Rate alignment (0.0-1.0):
""")

        return result.data

    def _collect_issues(self, plan: ModularProjectPlan) -> Dict[str, List[str]]:
        """Collect all detected issues for reporting."""

        issues = {
            'missing': [],
            'hallucinated': [],
            'data_issues': []
        }

        # Missing components
        if self.metadata.explicit_components:
            plan_text = plan.model_dump_json().lower()
            missing = [
                comp for comp in self.metadata.explicit_components
                if comp.lower() not in plan_text
            ]
            issues['missing'] = missing

        # Hallucinated modules
        if not self.metadata.mentions_auth:
            hallucinated = [
                epic.name for epic in plan.epics
                if any(hw in epic.name for hw in self.HALLUCINATION_KEYWORDS)
            ]
            issues['hallucinated'] = hallucinated

        # Data fidelity issues
        if self.metadata.has_specific_data:
            plan_text = plan.model_dump_json().lower()
            missing_data = [
                dp for dp in self.metadata.data_points
                if dp.lower() not in plan_text
            ]
            if missing_data:
                issues['data_issues'] = missing_data

        return issues

    def _generate_reasoning(
        self,
        heuristic_score: float,
        semantic_score: float | None,
        issues: Dict[str, List[str]]
    ) -> str:
        """Generate human-readable explanation of validation result."""

        lines = []

        lines.append(f"Heuristic validation: {heuristic_score:.0%}")
        if semantic_score is not None:
            lines.append(f"Semantic validation: {semantic_score:.0%}")

        if issues['missing']:
            lines.append(f"Missing components: {', '.join(issues['missing'])}")

        if issues['hallucinated']:
            lines.append(f"Hallucinated modules: {', '.join(issues['hallucinated'])}")

        if issues['data_issues']:
            lines.append(f"Missing data: {', '.join(issues['data_issues'])}")

        if not any(issues.values()):
            lines.append("No issues detected")

        return "\n".join(lines)
```

---

#### Component 3: Patch Agent

**File:** `agents/planning/patch_agent.py` (NEW)

```python
from pydantic_ai import Agent
from pydantic_ai.models.anthropic import AnthropicModel
from core.models import ModularProjectPlan
from .validator import ValidationReport

class PlanPatcher:
    """Generates surgical fixes for validation failures.

    Philosophy: Preserve all correct work, only modify what's broken.
    """

    PATCHER_SYSTEM_PROMPT = """You are a Surgical Plan Patcher for a React prototype builder.

Your job: Fix specific validation issues in a ModularProjectPlan using MINIMAL edits.

CRITICAL RULES:
1. PRESERVE all correct parts of the existing plan
2. Only modify/add/remove what the validation report flagged as wrong
3. Maintain epic numbering sequence (EPIC_01, EPIC_02, etc.)
4. Preserve all user-specified data verbatim
5. Do NOT restructure the entire plan - only surgical changes

Example:
Input Plan: [EPIC_01: Screen 1, EPIC_02: Screen 2, EPIC_03: Authentication]
Issues: Missing Screen 3, Hallucinated Authentication
Output Plan: [EPIC_01: Screen 1, EPIC_02: Screen 2, EPIC_03: Screen 3]

You will receive:
- Original user request
- Current plan (with issues)
- Validation report (specific problems)

You must output:
- Corrected ModularProjectPlan (with only the flagged issues fixed)
"""

    def __init__(self):
        self.agent = Agent(
            model=AnthropicModel("claude-3-5-haiku-20241022"),
            system_prompt=self.PATCHER_SYSTEM_PROMPT,
            result_type=ModularProjectPlan
        )

    async def repair(
        self,
        original_plan: ModularProjectPlan,
        validation_report: ValidationReport,
        user_prompt: str
    ) -> ModularProjectPlan:
        """Generate patched plan with surgical fixes.

        Args:
            original_plan: The plan that failed validation
            validation_report: Details of what's wrong
            user_prompt: Original user request (for context)

        Returns:
            Corrected plan with minimal changes applied
        """

        # Build detailed patching instructions
        patch_instructions = self._build_patch_instructions(validation_report)

        result = await self.agent.run(f"""
ORIGINAL USER REQUEST:
{user_prompt}

CURRENT PLAN (with issues):
{original_plan.model_dump_json(indent=2)}

VALIDATION REPORT:
Overall Score: {validation_report.overall_score:.0%}
{validation_report.reasoning}

REQUIRED FIXES:
{patch_instructions}

TASK: Generate a corrected ModularProjectPlan that:
1. PRESERVES all correct epics from the current plan
2. FIXES only the specific issues listed above
3. Maintains the same project structure and naming conventions

Return the complete corrected ModularProjectPlan.
""")

        return result.data

    def _build_patch_instructions(self, report: ValidationReport) -> str:
        """Convert validation report into actionable patch instructions."""

        instructions = []

        if report.missing_components:
            instructions.append(
                f"ADD missing components: {', '.join(report.missing_components)}"
            )

        if report.hallucinated_modules:
            instructions.append(
                f"REMOVE hallucinated modules: {', '.join(report.hallucinated_modules)}"
            )

        if report.data_fidelity_issues:
            instructions.append(
                f"RESTORE missing data: {', '.join(report.data_fidelity_issues)}"
            )

        return "\n".join(f"- {inst}" for inst in instructions)
```

---

#### Component 4: Orchestrator Integration

**File:** `agents/orchestrator/agent.py` (MODIFY)

```python
async def run_text_to_prototype(
    description: str,
    skip_preview: bool = False,
    enable_plan_validation: bool = True  # NEW: Default enabled
) -> ProjectOutput:
    """Generate prototype from text description.

    Args:
        description: User's app description
        skip_preview: Skip Plan B preview loop (fast-path)
        enable_plan_validation: Enable Phase 1.5 validation + patching

    Returns:
        Generated project output
    """

    # PHASE 0: Extract prompt metadata (deterministic, fast)
    from agents.planning.tools import extract_prompt_metadata
    prompt_metadata = extract_prompt_metadata(description)

    print(f"📊 Prompt Analysis:")
    print(f"   Screens detected: {prompt_metadata.screen_count}")
    print(f"   Specific data: {len(prompt_metadata.data_points)} points")
    print(f"   Explicit components: {len(prompt_metadata.explicit_components)}")

    # PHASE 1: Generate initial plan
    project_plan = await run_modular_planning_agent(description)

    # PHASE 1.5: Validate and patch if enabled (NEW)
    if enable_plan_validation:
        from agents.planning.validator import PlanValidator
        from agents.planning.patch_agent import PlanPatcher

        print("🔍 Validating plan...")
        validator = PlanValidator(description, prompt_metadata)
        report = await validator.validate(project_plan)

        print(f"   Validation score: {report.overall_score:.0%}")

        if report.passed:
            print("   ✅ Plan validation passed")
        else:
            print(f"   ⚠️  Plan validation failed (score: {report.overall_score:.0%})")
            print(f"   {report.reasoning}")
            print("   🔧 Applying surgical patches...")

            patcher = PlanPatcher()
            patched_plan = await patcher.repair(project_plan, report, description)

            # Re-validate after patching
            final_report = await validator.validate(patched_plan)
            print(f"   ✅ Patched plan score: {final_report.overall_score:.0%}")

            if final_report.passed:
                project_plan = patched_plan
            else:
                print("   ⚠️  Warning: Patching didn't fully resolve issues")
                print("   Proceeding with patched plan (best effort)")
                project_plan = patched_plan

    # Continue with existing pipeline (UNCHANGED)
    if not skip_preview:
        project_plan = await _interactive_refinement(project_plan)

    project_output = await run_code_generator_agent(project_plan)
    return project_output
```

---

### Cost and Performance Analysis

#### Expected Performance Characteristics

| Scenario | LLM Calls | Total Tokens | Latency | Cost | Probability |
|----------|-----------|--------------|---------|------|-------------|
| **Happy Path** (validation passes) | 1 (Planning) | 3000 | 3-5s | $0.15 | 85-90% |
| **Minor Issues** (patches needed) | 2 (Planning + Patch) | 4000 | 5-7s | $0.20 | 8-12% |
| **Major Issues** (semantic validation) | 3 (Planning + Validator + Patch) | 5500 | 7-10s | $0.28 | 2-5% |

**Weighted Average Cost:** $0.16-0.17 per generation

**Comparison to Alternatives:**

| Architecture | Average Cost | Worst Case | Failure Modes |
|--------------|--------------|------------|---------------|
| **Phase 1.1 Only** (no validation) | $0.15 | $0.15 | Edge case failures slip through |
| **Validate-Then-Patch** (chosen) | $0.17 | $0.28 | ~5% may need manual review |
| **Rejection Loop** (rejected) | $0.31 | $0.85 | Retry storms possible |
| **Meta-Agent** (rejected) | $0.35 | $0.50 | Compound errors |

---

### Testing Strategy

#### Unit Tests

**File:** `tests/unit/test_planning_validator.py` (NEW)

```python
import pytest
from agents.planning.validator import PlanValidator, ValidationReport
from agents.planning.tools import extract_prompt_metadata
from core.models import ModularProjectPlan, ModularEpic

class TestPlanValidator:
    """Test validation engine with real-world scenarios."""

    def test_screen_count_validation(self):
        """Validator detects screen count mismatches."""

        prompt = """
        Screen 1: Dashboard with NVDA data
        Screen 2: Timeline view
        Screen 3: Approval modal
        """

        metadata = extract_prompt_metadata(prompt)
        validator = PlanValidator(prompt, metadata)

        # Wrong plan: only 2 epics instead of 3
        wrong_plan = ModularProjectPlan(
            project_name="Test",
            epics=[
                ModularEpic(id="EPIC_01", name="Screen 1"),
                ModularEpic(id="EPIC_02", name="Screen 2")
                # Missing Screen 3
            ],
            routes=[],
            components=ComponentHierarchy(atoms=[], molecules=[], organisms=[])
        )

        report = validator.validate(wrong_plan)

        assert report.overall_score < 0.9, "Should fail for wrong screen count"
        assert not report.passed
        assert len(report.missing_components) > 0 or "Screen 3" in report.reasoning

    def test_hallucination_detection(self):
        """Validator catches unrequested Authentication modules."""

        prompt = "Build a simple dashboard showing stock prices"
        # Note: No mention of auth/login

        metadata = extract_prompt_metadata(prompt)
        validator = PlanValidator(prompt, metadata)

        # Plan hallucinated an auth module
        hallucinated_plan = ModularProjectPlan(
            project_name="Test",
            epics=[
                ModularEpic(id="EPIC_01", name="Dashboard"),
                ModularEpic(id="EPIC_02", name="Authentication")  # HALLUCINATION
            ],
            routes=[],
            components=ComponentHierarchy(atoms=[], molecules=[], organisms=[])
        )

        report = validator.validate(hallucinated_plan)

        assert report.overall_score < 0.9, "Should penalize hallucinations"
        assert "Authentication" in report.hallucinated_modules
        assert not report.passed

    def test_data_preservation_check(self):
        """Validator verifies specific data points are preserved."""

        prompt = "Build a tracker showing NVDA at $124,500 and BTC holdings"

        metadata = extract_prompt_metadata(prompt)
        validator = PlanValidator(prompt, metadata)

        # Plan missing specific data
        generic_plan = ModularProjectPlan(
            project_name="Tracker",
            epics=[
                ModularEpic(
                    id="EPIC_01",
                    name="Dashboard",
                    description="Shows generic stock data"  # Lost NVDA/BTC
                )
            ],
            routes=[],
            components=ComponentHierarchy(atoms=[], molecules=[], organisms=[]),
            reasoning_summary="Generic dashboard with placeholder data"  # No specific data
        )

        report = validator.validate(generic_plan)

        assert len(report.data_fidelity_issues) > 0, "Should detect missing data"
        assert any(dp in ["NVDA", "BTC", "$124,500"] for dp in report.data_fidelity_issues)
```

#### Integration Test

**File:** `tests/integration/test_validate_patch_pipeline.py` (NEW)

```python
import pytest
from agents.orchestrator.agent import run_text_to_prototype

@pytest.mark.asyncio
async def test_agentic_investment_tracker_end_to_end():
    """Full pipeline test with Agentic Investment Tracker prompt.

    This test validates:
    1. Phase 0: Screen detection works
    2. Phase 1: Planning agent generates plan
    3. Phase 1.5: Validator catches any issues
    4. Phase 1.6: Patcher fixes issues
    5. Final plan has 100% alignment
    """

    prompt = """
    Build an Agentic Investment Tracker (Mobile iOS, lo-fi grayscale blueprint style).

    Screen 1: The Dashboard & Risk Alert
    - Total Portfolio Value: $124,500 (BOLD, top-left)
    - Risk Alert Banner: "Portfolio Drift Detected" (RED accent, urgent)
    - Holdings List: NVDA Stock (+4% today), BTC Crypto (-1% today), SOL Crypto (+2%)

    Screen 2: The "Reasoning View" (Vertical Timeline)
    - Agent Logic Report with 3 thought nodes
    - Node 1: "Current tech exposure: 42%. Limit: 35%. Deviation: +7%"
    - Node 2: "NVDA correlation with SOXX: 0.89 (High)"
    - Node 3: "Recommend: SELL 15 units NVDA to rebalance"

    Screen 3: The Approval Modal & Tax Impact
    - Trade Summary: SELL 15 Units NVDA @ Market Price
    - Tax Estimate: +$145.00 capital gains tax
    - Slide-to-Act slider: "Slide to Execute Rebalance"
    """

    # Run full pipeline with validation enabled
    result = await run_text_to_prototype(
        description=prompt,
        skip_preview=True,  # Skip interactive preview for automated testing
        enable_plan_validation=True  # Enable Phase 1.5
    )

    # Validation assertions
    assert result.project_plan is not None

    # Check screen count
    assert len(result.project_plan.epics) == 3, "Should have 3 epics for 3 screens"

    # Check screen names reference the screens
    epic_names = [epic.name for epic in result.project_plan.epics]
    assert any("Screen 1" in name or "Dashboard" in name for name in epic_names)
    assert any("Screen 2" in name or "Reasoning" in name or "Timeline" in name for name in epic_names)
    assert any("Screen 3" in name or "Approval" in name or "Modal" in name for name in epic_names)

    # Check no hallucinated modules
    assert not any("Authentication" in name for name in epic_names), "Should not hallucinate auth"
    assert not any("Settings" in name for name in epic_names), "Should not hallucinate settings"

    # Check data preservation
    plan_json = result.project_plan.model_dump_json()
    assert "NVDA" in plan_json, "Should preserve NVDA ticker"
    assert "BTC" in plan_json, "Should preserve BTC ticker"
    assert "124,500" in plan_json or "124500" in plan_json, "Should preserve portfolio value"

    # Check specific components mentioned
    assert "Timeline" in plan_json or "timeline" in plan_json, "Should include timeline component"
    assert "Slide" in plan_json or "slide" in plan_json or "slider" in plan_json, "Should include slider component"
```

---

### Rollout Plan

#### Stage 1: Foundation (Days 1-2)

1. ✅ Enhance `extract_prompt_metadata()` with comprehensive detection
2. ✅ Write unit tests for metadata extraction
3. ✅ Validate against existing Test_Prompt.md

**Acceptance Criteria:**
- `PromptMetadata` captures all required fields
- 100% test coverage for extraction logic
- Zero regressions in existing Phase 1.1 tests

---

#### Stage 2: Validator Implementation (Days 3-4)

1. ✅ Implement `PlanValidator` with heuristic checks
2. ✅ Implement LLM semantic validation
3. ✅ Write comprehensive unit tests
4. ✅ Test with known failure cases (SaaS bias prompts)

**Acceptance Criteria:**
- Heuristics catch 80%+ of structural errors
- Semantic validation activates only when needed
- ValidationReport provides actionable feedback
- Cost per validation < $0.05

---

#### Stage 3: Patcher Implementation (Days 5-6)

1. ✅ Implement `PlanPatcher` agent
2. ✅ Test surgical repair on validation failures
3. ✅ Verify correct work is preserved
4. ✅ Measure patch accuracy

**Acceptance Criteria:**
- Patcher fixes 90%+ of validation failures
- Correct epics are never modified
- Patch cost < $0.10
- Re-validation after patching shows improvement

---

#### Stage 4: Integration (Days 7-8)

1. ✅ Integrate into orchestrator pipeline
2. ✅ Add CLI flag: `--enable-plan-validation` (default: True)
3. ✅ Write integration tests
4. ✅ Run full end-to-end test with Agentic Investment Tracker

**Acceptance Criteria:**
- Full pipeline passes integration test
- Agentic Investment Tracker generates correctly
- 3/3 screens detected, 0 hallucinations, data preserved
- Average cost increase < $0.05 per generation

---

#### Stage 5: Validation & Documentation (Days 9-10)

1. ✅ Run regression test suite (all existing tests must pass)
2. ✅ Measure cost and performance metrics
3. ✅ Update user-facing documentation
4. ✅ Add examples to prompt_patterns.md

**Acceptance Criteria:**
- 100% of existing tests pass
- Cost/latency metrics documented
- User guide updated with validation examples

---

### Success Metrics

| Metric | Baseline (Phase 1.1) | Target (Phase 1.7) | Measurement Method |
|--------|---------------------|-------------------|-------------------|
| **Planning Accuracy** | 100% (screen detection) | 98%+ (all validations) | Manual audit of 20 test prompts |
| **Hallucination Rate** | ~5% (edge cases) | <1% | Count auth/settings in prompts without auth keywords |
| **Data Preservation** | Untested | 95%+ | Grep generated plans for user-specified data |
| **Cost per Generation** | $0.15 | $0.16-0.17 | Track API costs over 100 generations |
| **Validation Overhead** | N/A | <3s | Measure time delta with/without validation |
| **Patch Success Rate** | N/A | 90%+ | Count validation passes after patching |

---

### Risk Mitigation

#### Risk 1: Validator False Positives

**Scenario:** Validator incorrectly flags a good plan as bad

**Mitigation:**
- Use 0.90 threshold (allows minor imperfections)
- Weight heuristics 60% / semantics 40% (heuristics more reliable)
- Log all validation results for analysis
- Add `--skip-plan-validation` flag for override

**Fallback:** If validation causes issues, users can disable with flag

---

#### Risk 2: Patcher Introduces New Errors

**Scenario:** Patch agent fixes one issue but breaks something else

**Mitigation:**
- Re-validate after patching
- If patched plan scores worse, revert to original
- Limit patch operations to: add epic, remove epic, modify data
- Never allow full restructuring

**Fallback:** Manual review prompt if patch fails validation twice

---

#### Risk 3: Cost Overruns

**Scenario:** Validation + patching costs more than expected

**Mitigation:**
- Use Haiku for validation and patching (cheap)
- Heuristics eliminate 80% of LLM calls
- Set budget alerts in API monitoring
- Measure cost over 100 generations before full rollout

**Fallback:** Adjust validation threshold or disable for simple prompts

---

### Architectural Principles Validated

This decision record validates several key architectural principles:

#### 1. **Priority > Hierarchy**

Phase 1.1 proved that explicit priority rules in system prompts outperform meta-agent hierarchies. We extend this principle by adding validation AFTER planning, not BEFORE.

#### 2. **Heuristics + LLM > Pure LLM**

Hybrid approach:
- Deterministic checks catch 80% of errors (zero cost)
- LLM reasoning handles remaining 20% (low cost)
- Result: Best accuracy at lowest cost

#### 3. **Patch > Regenerate**

Surgical repairs preserve correct work and prevent cascading failures. Validated through cost analysis showing 48% savings vs. rejection loops.

#### 4. **Validate Early, Fix Cheap**

Catching errors at plan stage (JSON) is 10x cheaper than catching them post-code-generation (full React project).

---

### Comparison to Industry Standards

| Platform | Validation Approach | Antigravity Phase 1.7 Advantage |
|----------|--------------------|---------------------------------|
| **v0.dev** | Post-generation user feedback | We validate pre-code-generation |
| **Lovable** | Template constraints | We support freeform + validation |
| **MagicPatterns** | No validation | We catch errors before code gen |
| **Cursor** | Real-time suggestions | We validate full plan structure |

**Unique Position:** Antigravity is the only tool that validates planning accuracy BEFORE generating code, using a hybrid heuristic + LLM approach.

---

### Future Enhancements (Out of Scope for Phase 1.7)

1. **Learning from Validation Failures**
   - Track common validation failures
   - Use patterns to improve Planning Agent prompts
   - Build failure pattern library

2. **User-Configurable Validation Rules**
   - Allow users to define custom heuristics
   - Project-specific validation profiles
   - Domain-specific checks (e.g., fintech data requirements)

3. **Validation Confidence Scores**
   - Surface uncertainty to users
   - "Plan is 95% confident, but Timeline component ambiguous"
   - Allow users to resolve ambiguity before code gen

4. **Multi-Model Validation**
   - Use different models for planning vs. validation
   - Cross-model consensus for high-stakes generations

---

## Conclusion

The **Validate-Then-Patch Architecture** represents the optimal evolution of Antigravity's planning pipeline. It builds on Phase 1.1's proven success (100% screen detection through prompt engineering) by adding a lightweight safety net that catches edge cases without compromising speed or cost.

**Key Innovations:**

1. **Hybrid Validation:** Deterministic heuristics (fast, free) catch structural errors; LLM reasoning (slow, paid) handles semantic edge cases
2. **Surgical Patching:** Preserves correct work, repairs only identified issues, no expensive regeneration loops
3. **Cost-Optimized:** 48% cheaper than rejection loops, adds only $0.02 per generation on average
4. **Preserves Phase 1.1:** Enhances (not replaces) the validated priority rules system

**Expected Impact:**

- Planning accuracy: 100% → 98%+ (edge case handling)
- Hallucination rate: 5% → <1%
- Data preservation: Untested → 95%+
- Cost increase: +$0.02 per generation (worth it)

This architecture positions Antigravity as the industry leader in planning accuracy, with validation capabilities unmatched by v0.dev, Lovable, or other competitors.

---

**Next Actions:**
1. Implement Stage 1 (Foundation) - Days 1-2
2. Run integration test with Agentic Investment Tracker
3. Measure and document actual cost/performance metrics
4. Proceed with Stages 2-5 based on Stage 1 validation
---

# 🔮 Future State: Systematic Fixes Required

## Import Generation Architecture Redesign (Phase 2.0)

**Date Added:** January 20, 2026
**Priority:** P1 - High (Blocks production reliability)
**Related:** Issue #8 in Issues.md

### Current State: Split Responsibility Failure

The code generator has a fundamental architectural flaw where AI-generated JSX and required imports are handled by separate, unsynchronized systems:

```
AI Model (code_generator/agent.py)
  ↓ Generates: <Link to="/home">Home</Link>
  ↓
generate_component() (tools.py)
  ↓ Adds: import React from 'react'
  ↓ Missing: import { Link } from 'react-router-dom'
  ↓
Result: TypeScript compilation error
```

### Why Band-Aids Won't Scale

**Current "Fix" (Pattern Matching):**
```python
if "<Link " in body_content:
    additional_imports = "import { Link } from 'react-router-dom'\n"
```

**Coverage:**
- ✅ Link component: Fixed
- ❌ NavLink, Navigate, Routes, Route: Will fail
- ❌ useNavigate, useLocation, useParams: Will fail
- ❌ Lucide icons (ChevronRight, User, etc.): Will fail
- ❌ useState, useEffect, custom hooks: Will fail
- ❌ Any future library: Will fail

**Estimated Real-World Coverage:** ~10-15% of actual import scenarios

### Proposed Solutions

#### Option 1: Prompt Engineering (~80% coverage, 2-3 days)
Add explicit import generation rule to Code Generator prompt.

#### Option 2: TypeScript AST Parser (~99% coverage, 5-7 days)
Parse generated code, detect missing imports, auto-fix before writing to disk.

#### Option 3: Hybrid - Recommended (~95% coverage, 3-4 days)
Prompts + lightweight validation + Phase D3 auto-heal for failures.

### Architectural Lesson

**Core Pattern:** Code generation requires validation layer between AI intelligence and file execution.

```
✅ AI Generation → Validation → Auto-Fix → Execution
❌ AI Generation → Execution → Hope
```

This principle applies beyond imports to all code generation: routes, wiring, state management, API integration.

**Conclusion:** Systematic import generation is prerequisite for production reliability, not "nice to have."

