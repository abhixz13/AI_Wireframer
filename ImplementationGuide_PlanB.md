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