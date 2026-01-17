---
description: Set the active Product Area and Feature context for the session.
argument-hint: [Product Area] [Product Feature]
---

# Context Manager

**Purpose:** Sets the "Active Context" for the current session. This allows subsequent commands (like `/journal`, `/wireframe`, `/prd`) to automatically infer the correct Project Area and Feature without requiring repetitive arguments.

## Usage

```bash
/context [Product Area] [Product Feature]
/context clear
```

## Behavior

1.  **Clear Context**:
    *   **Input**: `/context clear`
    *   **Action**: Remove any active session context.
    *   **Output**: "✅ Context cleared. You are now in general mode."

2.  **Validate Input**:
    *   Read `simulation-data/project-state/project-state.md`.
    *   Check if the provided `[Product Area]` exists as a section (e.g., "Area: Virtual Appliance").
    *   Check if the `[Product Feature]` exists in the table under that Area.

3.  **Set Context**:
    *   If valid, store this context in the active session memory (or output a confirmation that instructs the agent to remember it).
    *   **Output**: "✅ Context set to **[Product Area]** > **[Product Feature]**. All future commands will default to this scope."

4.  **Handle Invalid Input**:
    *   If the Area or Feature is not found, list the available options from `project-state.md`.
    *   **Output**: "❌ Feature not found. Available options:\n- Virtual Appliance > Unified Edge Device Claiming\n- ..."

## Examples

```bash
/context "Virtual Appliance" "Unified Edge Device Claiming"
/context "AI Infrastructure" "AI Infrastructure Monitoring"
```
