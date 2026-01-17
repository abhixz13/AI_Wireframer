# Antigravity Plan Option B: The High-Fidelity Iteration Strategy

## 🎯 Strategic Objective
To provide a world-class prototyping experience where users can refine the **Design Architecture (Blueprint)** in real-time before committing to the full production codebase. This minimizes LLM hallucinations, maximizes cost-efficiency, and ensures 100% user alignment.

---

## 🏗️ Refinement Loop Architecture

The system operates in a **State Loop**. The "Final Build" is a milestone, not the starting point.

```
[PLANNING/VISION] → [PROJECT PLAN JSON (v1)]
       ↑                      ↓
       ↑              [DRAFTING TOOL] → [preview.html]
       ↑                      ↓
[MODIFICATION AGENT] ← [USER FEEDBACK]
(Blueprint Mode)       ("Make header blue")
       ↓                      ↓
[PROJECT PLAN JSON (v2)] → [BUILD COMMAND] → [CODE GENERATOR]
```

---

## 📊 1. Data Model Specification

To enable this, `core/models.py` must be upgraded to hold "Stateful Intent."

### 1.1 Theme & Style Tokens
Allows for global, rather than component-level, styling modifications.
- `primary_color`: Hex or Tailwind base (e.g., `blue-600`).
- `border_radius`: Mapping (e.g., `8px`, `rounded-lg`).
- `typography`: Font family and scale.
- `dark_mode`: Boolean flag.

### 1.2 Versioning & Snapshots
Each `ProjectPlan` becomes an immutable snapshot.
- `version_id`: Incrementing integer.
- `parent_version`: Pointer to the previous state (enables Rollback).
- `change_log`: Brief description of what was modified in this iteration.

---

## 🛠️ 2. The Fast-Drafting Tool (Visual Preview)

The **Drafting Tool** is a high-speed utility that bypasses React/TypeScript to show immediate visual results.

### 2.1 Preview Generation logic
- Consumes the `ProjectPlan` JSON.
- Generates a single, standalone `index.html`.
- **Styling**: Injects a Play CDN for Tailwind CSS (`<script src="https://cdn.tailwindcss.com"></script>`).
- **Layout**: Renders the "Organisms" and "Molecules" using the `ThemeTokens`.
- **Navigation**: Generates a simple "Navigation Explorer" sidebar to swap between mapped pages in the preview.

### 2.2 Benefits
- **Zero Install**: Does not require `npm install` to preview.
- **Speed**: Renders in < 2 seconds.
- **Portability**: User can open the file in any browser without a dev server.

---

## 🤖 3. Modification Agent (Blueprint Mode)

The Modification Agent is "Re-Primed" to treat the JSON Blueprint as its primary working memory.

### 3.1 Prompt Strategy
The agent is instructed to **ONLY return a JSON Delta** or a full updated `ProjectPlan` object.
- **Constraint**: "Do not generate code. Only update the structural intent."
- **Logic**: If the user says "Add an auth flow," the agent adds `/login` and `/signup` to the `routes` list and injects `AuthContext` into `global_contexts`.

### 3.2 Key Refinement Capabilities
- **Structural**: Adding/Removing pages, changing route hierarchy.
- **Thematic**: Updating global visual tokens (Radius, Color, Spacing).
- **Component-Level**: Changing props or descriptions inside the `ComponentHierarchy`.

---

## 🎮 4. Orchestrator Loop Control

The Orchestrator transitions from a "Linear Script" into a "Session Manager."

### 4.1 State Transitions
1. **INITIALIZING**: Running Planning/Vision.
2. **DRAFTING**: Visualizing `preview.html`. Waiting for user input.
3. **REFINING**: Handing feedback to the Modification Agent.
4. **IDLE (Ready)**: Validated plan ready for production build.

### 4.2 User Commands (Session-Aware)
- `/preview`: Re-generates and opens the `preview.html`.
- `/refine <feedback>`: Sends feedback to the Blueprint Mode agent.
- `/history`: Lists available plan versions and their change logs.
- `/rollback <v_id>`: Reverts the active plan to a specific version.
- `/finalize`: Breaks the loop and invokes the **Code Generator Agent**.

---

## 📂 5. File System & Persistence

The project directory (`output/<project_name>/`) will store its own "Brain State."

```
output/<project_name>/
├── .antigravity/
│   ├── history/            # Store all plan_vN.json snapshots
│   └── active_plan.json    # The current source of truth
├── preview.html            # The visually rendered draft
└── [FINAL_CODEBASE]/      # Populated ONLY after /finalize
```

---

## ✅ Implementation Roadmap

1. **Phase A**: Model Upgrade (`core/models.py`) and Persistence logic.
2. **Phase B**: Drafting Tool implementation (The HTML/Tailwind generator).
3. **Phase C**: Modification Agent "Blueprint Mode" Prompt Engineering.
4. **Phase D**: Orchestrator refined loop and command registration.
