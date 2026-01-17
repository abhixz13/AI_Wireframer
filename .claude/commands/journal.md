---
description: Manually update the project journal (decisions, tasks, status)
argument-hint: <update context>
---

# Digital Journal Command

**Purpose:** Manually update the `project-state.md` file with natural language. This acts as the "Write" operation for the agent's memory.

## Workflow

### Step 1: Parse Input

**Arguments:**
- **Update Context:** The natural language update from the user.

**If arguments are missing:**
- Ask the user: "What would you like to log in the journal? (e.g., 'Decided X', 'Need to do Y', 'Project Z is delayed')"

### Step 2: Analyze & Classify

Analyze the user's input to determine the **Type** of update:

1.  **Decision:** "We decided...", "Agreed to...", "Chose X over Y"
    *   *Action:* Add to `## 📝 Decision Log` with date.
2.  **Task / Open Loop:** "I need to...", "Remind me to...", "Action item..."
    *   *Action:* Add to `### 🔄 Open Loops`.
3.  **Project Status:** "Project X is delayed", "Y is on track"
    *   *Action:* Update the `Status` column in `### 🚦 Active Projects`.
4.  **Completion:** "Finished X", "Done with Y"
    *   *Action:* Remove item from `### 🔄 Open Loops`.
5.  **Backlog:** "Park this idea", "Maybe later..."
    *   *Action:* Add to `## 🧊 Backlog / Someday`.

### Step 3: Update State File

**Target File:** `simulation-data/project-state/project-state.md`

**Rules for Updating:**
- **Decisions:** Prepend to the top of the Decision Log section with today's date.
- **Tasks:** Append to the Open Loops list.
- **Explorations:** Add to `### 🧪 Active Explorations` with "Status: Ideation".
- **Initiatives/Features:**
    -   Locate the correct **Area** (e.g., "Virtual Appliance").
    -   Update the row for the **Initiative** (Feature).
    -   If the Initiative doesn't exist, ask user which Area it belongs to.
- **Do NOT** delete anything unless explicitly told to.

### Step 4: Confirm

Output a brief confirmation of what changed:
> "✅ **Journal Updated**
> - Added to Decision Log: [Summary]
> - Removed from Open Loops: [Task]"
