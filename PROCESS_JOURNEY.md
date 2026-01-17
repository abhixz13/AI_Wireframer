# Plan C: The AI Orchestration Process Journey

**Objective:** This document serves as the operational SOP (Standard Operating Procedure) for the Antigravity AI. It defines how the AI "stitches" together the various phases of **Plan C (Stateful Modular Synthesis)** to ensure a seamless, regression-free implementation walkthrough.

---

## 🌀 The Orchestration Meta-Loop

The journey follows a circular, iterative path for each **Epic**, encapsulated by global setup and final integration gates.

```mermaid
graph TD
    User([User Prompt]) --> P0[Phase 0: Vision Sketch]
    P0 --> P1[Phase 1: Spec Forge]
    P1 --> LoopStart{More Epics?}
    
    subgraph "The Epic Vertical Slice Loop"
    LoopStart -- Yes --> P2[Phase 2: Build Epic]
    P2 --> P3[Phase 3: High-Fi Demo Gate]
    P3 -- User: Refine --> P2
    P3 -- User: Approve --> P3_Freeze[State: FROZEN]
    P3_Freeze --> LoopStart
    end
    
    LoopStart -- No --> P4[Phase 4: Synthesis & Global Wiring]
    P4 --> P5[Phase 5: Production Readiness Evals]
    P5 --> ProjectDone([Project Ready])
```

---

## 🛑 Phase Handshakes & State Transitions

The AI must verify specific "Arrival Criteria" before proceeding to the next step.

### 1. The Blueprint Handshake (Phase 0 → Phase 1)
*   **AI Action:** Generate HTML Preview + `ProjectPlan` JSON.
*   **User Action:** (a)pprove the visual intent.
*   **Stitch Point:** The AI extracts the "Approved Vision" and passes it to the `Spec Forge Agent`.
*   **Next State:** `MODULAR_SPEC.md` is initialized.

### 2. The Epic Entry (Phase 1 → Phase 2)
*   **AI Action:** Select the highest priority `PENDING` epic.
*   **Logic:** Affinity Heuristic. Group components logically (e.g., "The Data Table" + "The Filter Bar").
*   **Next State:** Epic status changes from `PENDING` to `ACTIVE`.

### 3. The "Freeze" Protection (Phase 2 Operating Mode)
*   **AI Action:** Load context.
*   **Constraint:** "Is the file in the current Epic?"
    *   **Yes:** Edit with full autonomy.
    *   **No (Frozen):** Read for context only. Block all write operations.
    *   **No (Global):** If modification is required, trigger **Phase 2.1: Thaw Request**.

### 4. The High-Fi Gate (Phase 2 → Phase 3)
*   **AI Action:** Execute `Playwright` demo.
*   **Verification:** Comparing `Vision Sketch` (HTML) vs `Live Render` (React).
*   **Decision:** 
    *   **Delta > Threshold:** AI automatically proposes a self-correction pass.
    *   **Delta < Threshold:** Present to User with screenshot evidence.

### 5. Final Synthesis (Phase 4 Entry)
*   **AI Action:** Perform a "Holistic Review" of all `FROZEN` modules.
*   **Wiring:** Inject global providers (Redux/Zustand), Navigation links, and Theme overrides.
*   **Stitch Point:** Ensuring `src/App.tsx` correctly imports all frozen pages without index errors.

---

## 🎭 The User-AI Partnership Map (The "Walkthrough" Logic)

| Journey Step | AI Activity | User Value / Interjection |
| :--- | :--- | :--- |
| **P0: Vision Preview** | 100% Generative | "I like the layout, but make the cards narrower." |
| **P1: Spec Forge** | Technical Decomposition | Review the **Epic Roadmap** (Ensure nothing is missing). |
| **P2: Building Logic** | Focused Code Generation | Hands-off. High-speed execution. |
| **P3: Demo Gate** | Automated Verification | "The filter button works, but add a reset option." |
| **P4: Global Wiring** | Precision Stitching | Verify cross-page navigation works as intended. |
| **P5: Final Eval** | Security/A11y/Perf Scans | Review the logic/security report. |

---

## 🛠️ Self-Healing & Walkthrough Recovery

If the AI encounters a build error or context loss during the journey, it must follow this **Recovery Protocol**:
1.  **State Check:** Re-read `.antigravity/state.json` to identify the last "Known Good" frozen epic.
2.  **Modular Isolation:** Re-generate only the files in the current `ACTIVE` epic, treating `FROZEN` files as immutable truth.
3.  **Thaw Protocol:** If the fix requires changes to frozen code, explicitly pause and explain *why* stability must be broken.

---

**NEXT STEP FOR AI:** Refer to `TASK.md` under `Implementation_PlanC` and initiate **Phase 1: Persistence**.
