---
description: /draft - Generate copy-paste ready artifacts (Tickets, PRDs)
argument-hint: <type: ticket|prd|memo> <topic> [--save]
---

# /draft - The Scribe

The `/draft` command turns your ideas into structured, formatted documents.

## Usage

```bash
/draft [type] [topic] [flags]
```

**Types:**
*   `ticket`: Draft a Jira/Linear ticket.
*   `prd`: Draft a Product Requirements Document.

**Flags:**
*   `--save`: Save the draft to a local file instead of printing to chat.
*   `--context [files]`: List of files to use as reference material (e.g., meeting notes, existing docs).

## Examples

*   `/draft ticket "Offline Policy for Edge"` -> Prints Markdown to chat.
*   `/draft prd "SaaS Appliance" --save` -> Saves to `drafts/SaaS-Appliance/YYYY-MM-DD-saas-appliance.md`.
*   `/draft prd "New Feature" --context notes.txt architecture.md` -> Uses files as context.

## Logic

### 1. Context Gathering
*   Read `simulation-data/project-state/project-state.md` to understand the current Portfolio and Focus.
*   **Read Product Knowledge Base:**
    *   Read all `.md` files in `simulation-data/product-KB/`.
    *   This ensures we have full context (Definitions, Strategy, Design specs).
*   **Resolve References:**
    *   If the topic mentions an ID (e.g., "JIRA-203"), find the matching file in `simulation-data/` and read it.
*   **If `--context` flag is present:**
    *   Read the content of the specified files.
    *   Inject this content into the prompt as "Reference Material".
*   If `topic` is vague, ask clarifying questions.

### 2. Skill Invocation
*   If `type == ticket`: Invoke `draft-ticket` skill.
*   If `type == prd`: Invoke `prd-writer` skill (The Expert).

### 3. Output Handling (The "Chat First" Rule)

**Default (No Flag):**
*   Print the generated Markdown content directly to the chat window.
*   User Action: Copy-paste into Jira/Confluence.

**With `--save` Flag:**
1.  **Determine Path:** `drafts/{Portfolio}/{YYYY-MM-DD}-{slug}.md`
2.  **Ensure Directory:** Create `drafts/{Portfolio}` if missing.
3.  **Write File:** Save the content.
4.  **Notify:** "Saved draft to `{path}`. You can edit it there."

## Maintenance Policy
*   **Retention:** Drafts are temporary.
*   **Cleanup Rule:** Delete files in `drafts/` that are older than **3 months**.
*   *(Note: Automated cleanup requires Phase 4 Triggers. For now, please delete manually.)*
