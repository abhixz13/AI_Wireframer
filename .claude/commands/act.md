---
description: /act - Autonomous Dispatcher to clear Open Loops
argument-hint: [task] [context]
---

# /act - The Dispatcher

This command turns the Agent into an **Autonomous Worker**. It reads the `project-state.md` and proactively executes the work required to close Open Loops.

## Logic

### 1. The Scan (Input)
 
 **Check for Arguments:**
 - **Task:** Specific task to execute (e.g., "Draft PRD for Feature X").
 - **Context:** Constraints or background (e.g., "Use existing research").
 
 **If arguments are provided:**
 - Use **Task** as the single "Open Loop" to process.
 - Use **Context** to guide tool selection and execution.
 
 **If NO arguments are provided:**
 - **Read:** `simulation-data/project-state/project-state.md` (to find Open Loops).
 
 **Always Read:**
 - **Read:** `COMMANDS_REFERENCE.md` (to understand ALL available tools).
 - **Read:** All `.md` files in `simulation-data/product-KB/` (Global Context).
 - **Read:** `simulation-data/project-config.yml` (Lens/Context).

### 2. The Map (Analysis & Resolution)
1.  **Iterate** through each item in **Open Loops**.
2.  **Resolve References:**
    *   Scan the text for IDs like `JIRA-XXX`, `LIN-XXX`, `PRD-XXX`.
    *   Search `simulation-data/` for matching files (e.g., `*JIRA-203*.md`).
    *   **Inject** these files as specific context for that task.
3.  **Classify Intent:**

| Intent Type | Keywords | Action |
| :--- | :--- | :--- |
| **Drafting** | "Draft", "Create", "Write", "Ticket", "PRD" | Invoke `draft-ticket` or `prd-writer` logic. |
| **Modification** | "Update", "Modify", "Fix", "Change" | Invoke `draft-ticket` or `prd-writer` with `--context`. |
| **Strategy** | "Strategy", "Vision", "Why", "Roadmap" | Invoke `strategy-framework`. |
| **Analytics** | "Metrics", "KPI", "Success", "Measure" | Invoke `metrics-framework`. |
| **Growth** | "Growth", "Loop", "Acquisition", "Retention" | Invoke `growth-loops`. |
| **Workflow** | "Sprint", "Feature", "Workflow", "End-to-End" | Invoke `/feature-sprint` with appropriate template. |

### 3. The Plan (Proposal)
Before executing, present a **Battle Plan**:

> **I have analyzed the Project State. Here is the plan to close open loops:**
> 1.  **[Drafting]** Create Jira ticket for "Reboot Persistence".
> 2.  **[Strategy]** Define "SaaS Appliance Strategy".
>
> **Shall I proceed?**

### 4. The Execution (Action)
If the user says **"Yes"** or **"Proceed"**:

1.  **Execute Item 1:**
    *   State: "Executing Step 1: [Action]..."
    *   *Perform the task.* (e.g., Generate the Markdown for the ticket).
    *   *If saving is enabled, save to `drafts/`.*
2.  **Execute Item 2:**
    *   State: "Executing Step 2: [Action]..."
    *   *Perform the task.*
3.  **Update State:**
    *   Ask: "Work complete. Shall I update `project-state.md` to close these loops?"

## Instructions for the Agent
*   You are **Proactive**. Do not wait for instructions on *how* to do the task. You know how.
*   **Consult `COMMANDS_REFERENCE.md`** to find the best tool for the job. Do not limit yourself to the table above if a better tool exists in the reference.
*   Use the **Skills** you have access to (`skills/`).
*   If a loop is vague (e.g., "Fix bug"), ask for clarification *before* adding it to the Battle Plan.
