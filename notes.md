# 📘 Antigravity System Blueprint: The Evolution of Autonomous Coding

**Version:** 4.0 (Autonomous Supervisor)
**Status:** VALIDATED
**Last Updated:** January 18, 2026
**Author:** Antigravity Team (Lead AI Engineer & GEMINI)

---

## 🏗️ 1. Executive Summary

This document serves as the comprehensive **Reference Blueprint** for the *Antigravity* system (`AI_Wireframer_Pro`). It details the journey from a simple "Text-to-Code" script to a fully autonomous, self-healing software factory. 

**For New Developers:** Read "Architecture & Integration" to understand the Agentic Workflow.
**For Product Managers:** Read "Evolution & Trade-offs" to understand the *Why* behind the features.

---

## 📜 2. The Evolutionary Journey

The system evolved through four distinct architectural epochs, each solving a critical failure mode of the previous generation.

### Phase A: The "One-Shot" Era (v1.0)
*   **Philosophy:** "Just prompt it."
*   **Mechanism:** A single massive prompt (`"Build a React App..."`) sent to GPT-4.
*   **The Failure:** 
    *   **Context Explosion:** Re-generating the app to fix one button required re-sending 20k tokens.
    *   **Blind Trust:** Users waited 5 minutes to see a result, often discovering it was wrong.
    *   **Hallucinations:** As the file count grew, the model forgot imports and invented libraries.
*   **Metric:** High Latency (5m+), High Cost ($2.00/run).

### Phase B: The "Preview-First" Era (v2.0)
*   **Philosophy:** "Measure twice, cut once."
*   **Key Innovation:** The **Drafting Tool** (`tools/drafting.py`).
*   **Mechanism:** Before writing Code, the system generates a lightweight HTML/Tailwind preview.
*   **The Win:** Users could "Cancel" a bad plan *before* paying for the expensive code generation.
*   **Ref:** `ImplementationGuide_PlanB.md`

### Phase C: Modular Synthesis (v3.0) — *The "Tesla Model X" Moment*
*   **Philosophy:** "Vertical Slicing & State Management."
*   **Key Innovation:** **The Frozen State** (`.antigravity/state.json`) & **Epic Loops**.
*   **Mechanism:** Instead of building the whole app, we build "Epics" (e.g., Sidebar, then Chart, then Logic).
*   **The "Secret Sauce":**
    *   **Context Capping:** When building Epic 3, we *hide* the implementation of Epic 1. We only show the **Interfaces**.
    *   **Freeze Protocol:** Finished files are marked `READ_ONLY`. The AI cannot hallucinate changes to them.
*   **The Win:** Infinite scalability. Building a 100-file app costs the same *per file* as a 10-file app.

### Phase D: The Autonomous Supervisor (v4.0)
*   **Philosophy:** "Code that heals itself."
*   **Key Innovation:** **Sentinel** (Monitor) + **Surgeon** (Patcher).
*   **Mechanism:**
    *   **D1 Sentinel:** Watches the `Vite` console logs in real-time.
    *   **D2 Visual Gate:** Uses Playwright to screenshot the app.
    *   **D3 Surgeon:** If Sentinel sees `ReferenceError: Zap is not defined`, the Surgeon *automatically* injects `import { Zap } from 'lucide-react'` without human help.
*   **The Win:** 90% Self-Recovery Rate (SRR) for common compile errors.

---

## 📐 3. System Architecture

The system is composed of **Six Key Agents** orchestrated by a central loop.

### A. The Agent Swarm
1.  **Vision Agent (The Eye):** Analyzes screenshots, extracts layout/colors.
    *   *Input:* Image Path. *Output:* JSON Spec.
2.  **Planning Agent (The Brain):** Converts User Request + Vision Spec into an "Epic Roadmap."
    *   *Output:* `MODULAR_SPEC.md`
3.  **Code Generator (The Hands):** Writes React/TypeScript code.
    *   *Constraint:* Can only touch `ACTIVE` files. Cannot touch `FROZEN` files.
4.  **Orchestrator (The Manager):** Managing the loop.
    *   *Responsibility:* Decides interaction, runs the build loop, manages state.
5.  **Sentinel (The Nervous System):** Monitors `stderr`/`stdout` of the dev server.
    *   *Key Tool:* `DevServerMonitor`.
6.  **Surgeon (The White Blood Cells):** Pattern-matches errors to fixes.
    *   *Key Tool:* `SurgicalPatcher`.

### B. The Core Loop (Plan C+D)
```mermaid
graph TD
    A[User Request] --> B(Spec Forge / Plan)
    B --> C{Epic Loop}
    C --> D[Code Gen Agent]
    D --> E[Vite Dev Server]
    E -- Crash! --> F[Sentinel Detects Error]
    F --> G[Surgeon Heals Code]
    G --> E
    E -- Success --> H[Visual Gate (Playwright)]
    H -- Approved --> I[Freeze Files (Update State)]
    I --> C
```

---

## ⚖️ 4. Key Trade-Offs & Decisions

| Decision | Alternative | Why we chose this |
| :--- | :--- | :--- |
| **Preview Mode (Plan B)** | Direct Code Gen | **User Confidence.** Building wrong code is expensive. HTML Previews are cheap/fast validation. |
| **Stateful "Freezing"** | Sending Full Context | **Token Viability.** Sending full context limits us to ~20 files before LLM destabilizes. Freezing allows 1000+ files. |
| **Surgical Patching (Regex)** | "Re-write File" (LLM) | **Cost & Speed.** An LLM rewrite costs $0.05/file. A Regex patch costs $0.00. |
| **Vertical Slicing (Epics)** | Layered (UI then Logic) | **Verifiability.** You can't test "Just Logic" easily. You *can* test a "Completed Login Page" instantly. |

---

## 📊 5. Evaluation Framework (Evals)

Refer to `EVALS.md` for the deep dive.

### Primary Metrics
*   **SRR (Self-Recovery Rate):** Target **>90%**.
    *   *Definition:* % of build errors fixed without user prompt.
*   **TTFV (Time To First Visual):** Target **<45s**.
    *   *Definition:* Time from "Start" to "First Screenshot" (Low-Fi or High-Fi).
*   **SHR (Semantic Hallucination Rate):** Target **<1%**.
    *   *Definition:* Frequency of inventing non-existent imports. Reduced via "Frozen Context."

---

## 🛠️ 6. Implementation Reference

### Key Concepts
*   **Privacy Bridge:** The logic that strips implementation details from `FROZEN` files before showing them to the LLM (Context Capping).
*   **Affinity Grouping:** The logic in `Spec Forge` that decides "Sidebar" and "Header" belong in the same Epic (minimizes fragmentation).
*   **Impact Mapping:** The logic that predicts if changing `Theme` will break `FROZEN` files (Blast Radius).

### Critical Files
*   `agents/orchestrator/agent.py`: The Main Loop.
*   `core/state_manager.py`: The "Brain" that tracks Frozen/Active files.
*   `tools/demo_agent.py`: The Playwright integration.
*   `agents/autonomous/sentinel/monitor.py`: The Log Watcher.

---

## 🔮 7. Future Scope (Phase F)
*   **The Smoke Tester:** A "User Proxy" agent that physically clicks through the app to find *Logic Errors* (404s, Blank Screens) that don't trigger *Build Errors*. (Documented in `ImplementationGuide_PlanB.md`).

---

## 🔧 8. Phase D+ Post-Launch Fixes (January 2026)

### Issue #1: The "SaaS Template Bias" Bug (Phase 1.1 Fix)

**Discovered:** January 18, 2026 (Agentic Investment Tracker build failure)

**Problem:**
The Planning Agent (Spec Forge) systematically failed on **screen-first specifications** (wireframes with "Screen 1", "Screen 2", "Screen 3" patterns).

**Root Cause:**
The `MODULAR_PLANNING_SYSTEM_PROMPT` provided only **technical layer decomposition** examples ("Authentication", "Dashboard", "Settings"). When users provided screen-sequence specs, the LLM pattern-matched to training data instead of user input.

**Evidence:**
```
User Input: "Screen 1: Risk Alert Dashboard with NVDA/BTC data"
             "Screen 2: Reasoning Timeline"
             "Screen 3: Approval Modal"

Planning Agent Output (WRONG):
  EPIC_01: Core Layout
  EPIC_02: User Dashboard
  EPIC_03: Authentication (hallucinated)
  EPIC_04: User Settings (hallucinated)

Alignment: 0/12 specification points matched
```

**Solution (Phase 1.1):**

1. **Prompt Re-Architecture** - Added Phase 0 priority rule:
```python
# OLD PROMPT (agents/planning/prompts.py:63-67)
"""You are the Principal Modular Architect for Antigravity.
Your goal is to decompose a React application into Independent Modular Epics.

### 🌀 MODULAR DECOMPOSITION RULES
1. Vertical Slicing: Group features into logical "Epics".
   (e.g., "Authentication", "Dashboard", "Product Management")."""

# NEW PROMPT (with Phase 0 priority)
"""You are the Principal Modular Architect for Antigravity.
Your goal is to decompose a React application into Independent Modular Epics.

### 🎯 PHASE 0: SCREEN SPECIFICATION DETECTION (HIGHEST PRIORITY)

**CRITICAL RULE**: Before applying any decomposition rules, scan for:
1. Numbered Screen Patterns: "Screen 1:", "Screen 2:", "Page 1:", etc.
2. Sequential Flow Indicators: "First screen shows...", "Then user sees..."
3. Screen-Specific Components: "Slide-to-Act", "Timeline", "Bottom Sheet"

**IF THE USER PROVIDES NUMBERED SCREEN SPECIFICATIONS:**
- Create Epics that map 1:1 to screens, NOT technical layers
- Epic names MUST reflect screen purposes: "EPIC_01: Risk Alert Dashboard (Screen 1)"
- Do NOT decompose into "Authentication", "Settings" unless explicitly requested
- Screen sequence takes ABSOLUTE PRIORITY over all template patterns

### 🌀 MODULAR DECOMPOSITION RULES (Apply ONLY if no screen specs detected)
1. Vertical Slicing: Group features into logical "Epics"..."""
```

2. **Tool Addition** - Implemented `extract_screen_sequences()`:
```python
# agents/planning/tools.py:187-309
def extract_screen_sequences(description: str) -> List[Dict[str, Any]]:
    """Detect numbered screen specifications in user prompts.

    Returns:
        [
            {
                "screen_num": 1,
                "name": "Risk Alert Dashboard",
                "keywords": ["dashboard", "alert", "banner"],
                "data_points": ["NVDA", "BTC", "$124,500", "4%"]
            },
            ...
        ]
    """
```

3. **Agent Tool Registration**:
```python
# agents/planning/agent.py:113-143
@modular_planning_agent.tool
def detect_screen_specifications(ctx: RunContext[dict], description: str) -> dict:
    """Use this tool FIRST before any decomposition to check if the user
    provided a screen-first specification pattern."""
    screens = extract_screen_sequences(description)
    return {
        "screen_count": len(screens),
        "screens": screens,
        "is_screen_first": len(screens) > 0,
    }
```

**Validation Results:**
```bash
$ python3 validate_phase1.py

BEFORE: EPIC_01: Core Layout, EPIC_02: User Dashboard,
        EPIC_03: Authentication, EPIC_04: Settings
        (0% spec alignment, hallucinated Auth/Settings)

AFTER:  EPIC_01: Dashboard & Risk Alert (Screen 1)
        EPIC_02: Reasoning View (Screen 2)
        EPIC_03: Approval Modal (Screen 3)
        (100% screen detection, 0 hallucinations)

✅ PHASE 1.1 VALIDATION PASSED
```

**Architectural Lesson:**
LLMs prioritize **example patterns** over **user input** when system prompts contain concrete examples without explicit priority rules. The fix: Place screen detection in "Phase 0" with HIGHEST PRIORITY labeling, ensuring it executes before template matching.

**Impact:**
- Screen-first wireframes now work correctly
- No more hallucinated Auth/Settings pages
- `extract_screen_sequences()` is reusable for future UI pattern detection

**Reference:** `ImplementationGuide_PlanB.md` lines 1398-1478 for full technical details.

---

**End of Blueprint**

---

## 🏗️ 9. Autonomous System Failures & Learnings (Antigravity Notes Run)

**Documented:** January 20, 2026
**Context:** The "Antigravity Notes" generation run exposed critical weaknesses in the autonomous error-handling architecture.

### Failure Mode: The "Blind Surgeon" Dilemma

**The Incident:** 
The autonomous system successfully detected a recursive crash in `App.tsx` and deployed a fix. However, the fix involved stripping the `MainLayout` wrapper to stop the recursion. This resulted in a running server (Code 200 OK) that displayed a "Blank Screen" (empty content shell) to the user.

**Key Learnings:**

1.  **Visual QA != Ping Check:**
    *   **Old Logic:** If the server returns 200 OK, the build is "Healthy."
    *   **Reality:** A blank white page returns 200 OK.
    *   **New Requirement:** Visual QA must use a Vision Model (e.g., GPT-4o) to semantically analyze the screenshot. It must ask: *"Does this page contain the Sidebar? Does it contain the Header?"* If not, the build is failed, even if the server is running.

2.  **The Coordination Cost of Complexity:**
    *   The system had multiple layers of "Self-Healing" (Sentinel, Surgeon, Orchestrator).
    *   When the Orchestrator introduced a bug (recursion), the Surgeon "fixed" it by breaking the UI. Then, the Orchestrator tried to re-apply the Layout, causing a fight.
    *   **Lesson:** Autonomous systems are fragile when agents fight for control of the same file.
    *   **Strategy:** In the event of a "Repair Loop" (detecting the same error > 3 times), the system should trigger a `ABORT_TO_USER` rather than fighting infinitely.

3.  **Simplicity > Surgery:**
    *   We built complex regex tools to "surgically patch" specific lines of code.
    *   This is prone to context errors (e.g., removing the import but leaving the usage).
    *   **Better Approach:** Revert to the last known good state (Unstaged changes after reset:
M	ImplementationGuide_PlanB.md
M	Issues.md
M	TASK.md
M	agents/autonomous/sentinel/__init__.py
M	agents/autonomous/sentinel/monitor.py
M	agents/autonomous/surgeon/patcher.py
M	agents/code_generator/agent.py
M	agents/code_generator/tools.py
M	agents/orchestrator/agent.py
M	agents/orchestrator/telemetry.py
M	agents/orchestrator/tools.py
M	agents/planning/agent.py
M	agents/planning/tools.py
M	agents/validation/__init__.py
M	agents/vision/agent.py
M	core/models.py
M	main.py
M	notes.md
M	tests/unit/test_planning_tools.py
M	tools/demo_agent.py) or regenerate the file entirely from the prompt. Complexity in the repair toolchain increases the blast radius of errors.

