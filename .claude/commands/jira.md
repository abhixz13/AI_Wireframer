---
description: Integrate JIRA Initiatives with Product State
argument-hint: <subcommand> [arguments]
---

# /jira - JIRA Integration for Product State

**Purpose:** Read-only integration between JIRA initiatives and your local product-state.md file.

**Core Principle:** Agent reads JIRA for context, writes to local files only. PM controls what's tracked.

## Subcommands

```bash
/jira link <JIRA-KEY>         # Link a JIRA Initiative to project-state
/jira refresh [JIRA-KEY]      # Re-sync from JIRA (one or all)
/jira status                  # Show linked initiatives
/jira context <JIRA-KEY>      # Deep-dive (user stories, deps)
/jira unlink <JIRA-KEY>       # Remove from tracking
```

## Usage Examples

```bash
/jira link JIRA-203
/jira refresh
/jira refresh JIRA-203
/jira status
/jira context JIRA-203
/jira unlink JIRA-203
```

---

## Implementation

### File Paths

- Cache: `simulation-data/jira-cache/`
- Context: `simulation-data/jira-cache/context/`
- Archive: `simulation-data/jira-cache/archived/`
- Project state: `simulation-data/project-state/project-state.md`
- Sync log: `simulation-data/jira-cache/sync-log.json`

### MCP Tools

Use Atlassian MCP tools to fetch JIRA data. Tool names will be discovered dynamically.

---

## Subcommand: `/jira link <JIRA-KEY>`

**Link a JIRA Initiative to project-state.md**

### Steps:

1. **Validate JIRA-KEY** (format: PROJ-123)

2. **Fetch from JIRA via Atlassian MCP:**
   - Title, description, key, status
   - Assignee (name, email)
   - Labels, components, due date
   - Created/updated timestamps
   - Epic link (if exists)
   - **User story count**: Query child issues of type "Story"
     - Count: total, done, in-progress, todo, blocked

3. **Display JIRA data:**
   ```
   I fetched {JIRA-KEY}: "{title}"

   From JIRA:
   - Status: {status}
   - User Stories: {total} total ({done} done, {in_progress} in-progress, {todo} todo)
   - Assigned to: {assignee_name}
   - Target: {due_date or "No due date"}
   - Labels: {labels}

   Now I need YOUR context as PM:
   ```

4. **Prompt PM for context:**
   - **Which Product Area?** (Virtual Appliance / AI Infrastructure / Monitoring / Other)
   - **Your PM status?** (🟢 Planning / 🟡 In Progress / 🔴 Blocked / 🔵 Reviewing)
   - **If Blocked, what's blocking you?**
   - **Why does this matter?** (business value, deals, strategy)

5. **Create cache file** at `simulation-data/jira-cache/{JIRA-KEY}.json`:
   ```json
   {
     "jira_key": "JIRA-203",
     "title": "...",
     "description": "...",
     "jira_status": "In Progress",
     "assignee": "jane@example.com",
     "assignee_name": "Jane Smith",
     "labels": ["federal", "security"],
     "components": ["API", "UI"],
     "due_date": "2026-03-31",
     "created": "2025-11-15T09:00:00Z",
     "updated": "2026-01-05T08:45:00Z",
     "user_stories": {
       "total": 8,
       "done": 5,
       "in_progress": 2,
       "todo": 1,
       "blocked": 0
     },
     "epic_link": "JIRA-200",
     "epic_name": "Edge Platform Q1",
     "pm_context": {
       "area": "Virtual Appliance",
       "pm_status": "Blocked",
       "pm_status_emoji": "🔴",
       "why_matters": "Federal air-gapped deployments (10 deals, $2M)",
       "blockers": "Security review decision needed by Jan 10",
       "key_docs": {}
     },
     "sync_metadata": {
       "last_synced": "2026-01-05T10:30:00Z",
       "synced_by": "jira_link",
       "changes_detected": []
     }
   }
   ```

6. **Update project-state.md:**
   - Find appropriate Product Area section
   - Add row to table (or create area if new):
   ```markdown
   <!-- JIRA:{JIRA-KEY} synced:YYYY-MM-DD -->
   | **[{JIRA-KEY}] {title}** | {pm_emoji} {pm_status} | {done}/{total} stories ✅ | {why_matters} | [Epic →](link) | Just now |
   ```

7. **Update sync log** (`sync-log.json`)

8. **If Blocked, ask about Decisions Pending:**
   ```
   I see this initiative is blocked. Should I add this to "Decisions Pending"?

   If yes, I need:
   - Decision title
   - Deadline
   - Stakeholders
   - Options
   ```

9. **Confirm:**
   ```
   ✓ Created jira-cache/{JIRA-KEY}.json
   ✓ Updated project-state.md under {Area}

   {Area} now shows:
   [{JIRA-KEY}] {title}
   - PM: {pm_status}
   - Eng: {done}/{total} stories done
   ```

---

## Subcommand: `/jira refresh [JIRA-KEY]`

**Re-sync JIRA data (one or all linked initiatives)**

### Single Initiative:

1. **Check if linked** (read cache file)
2. **Fetch fresh data from JIRA**
3. **Compare with cache** (detect changes in user_stories, status, assignee)
4. **Show diff:**
   ```
   {JIRA-KEY} changed since last sync ({time_ago}):

   JIRA Changes:
   - User Stories: {old} → {new} ({diff} completed!)
   - Status: {old} → {new}

   Your PM context (unchanged):
   - Status: {pm_status}

   Update project-state? (yes/no)
   ```
5. **If confirmed:**
   - Update cache (preserve `pm_context`)
   - Update `sync_metadata.last_synced`
   - Update project-state.md
   - Log in sync-log.json

### All Initiatives (no JIRA-KEY):

1. **Read sync log** for linked initiatives
2. **Loop through each**, fetch and compare
3. **Show summary:**
   ```
   Refreshed {count} linked initiatives:

   Changes:
   - {JIRA-KEY}: User stories {old} → {new}
   - {JIRA-KEY}: Status changed

   No changes:
   - {JIRA-KEY}: Up to date

   Update project-state? (yes/no)
   ```
4. **If confirmed, update all changed**

---

## Subcommand: `/jira context <JIRA-KEY>`

**Deep-dive for agent intelligence (NOT added to project-state)**

1. **Fetch core initiative**
2. **Fetch user stories:**
   - All child issues of type "Story"
   - Get: key, title, status, assignee
   - Group by: Done, In Progress, Todo, Blocked
3. **Fetch dependencies:**
   - Links: blocks, is blocked by, relates to
4. **Fetch recent activity:**
   - Recent comments (last 5-10)
   - Filter for PM if possible
5. **Save context cache** at `context/{JIRA-KEY}_context.json`
6. **Display summary:**
   ```
   {JIRA-KEY}: {title}

   === Core Initiative ===
   - {total} stories, {done} done
   - Target: {due_date}

   === User Stories ===
   Done ✅:
   - {KEY}: {title}

   In Progress 🔄:
   - {KEY}: {title}

   Blocked 🚫:
   - {KEY}: {title} (blocked by {blocker})

   Todo 📋:
   - {KEY}: {title}

   === Dependencies ===
   - Blocks: {list}
   - Blocked by: {list}

   === Recent Activity ===
   - {date}: {author} commented "{text}"
   ```

**Agent uses this for:**
- Answering PM questions
- Suggesting actions
- Drafting PRDs
- Smart recommendations in `/act`

---

## Subcommand: `/jira unlink <JIRA-KEY>`

**Remove from tracking (preserves PM notes)**

1. **Check if linked**
2. **Check for PM notes** in Decisions Pending, Active Explorations, PM Action Items
3. **Remove from Portfolio table** (delete row + HTML comment)
4. **Archive cache:**
   ```bash
   mv jira-cache/{KEY}.json jira-cache/archived/{KEY}_unlinked_{DATE}.json
   ```
5. **Update sync log**
6. **Confirm:**
   ```
   Unlinked {JIRA-KEY} from Portfolio.

   PM notes preserved in:
   - Decisions Pending: "{title}"

   Archived: jira-cache/archived/{KEY}_unlinked_{DATE}.json
   Re-link anytime: /jira link {KEY}
   ```

---

## Subcommand: `/jira status`

**Show linked initiatives and sync status**

1. **Read sync log**
2. **Group by Product Area** (read each cache file)
3. **Calculate staleness** (warn if >24h)
4. **Display:**
   ```
   JIRA Integration Status

   Linked Initiatives: {count}

   Virtual Appliance Area:
     ✓ {KEY} (synced {time_ago})
     ⚠ {KEY} (synced {time_ago} - stale!)

   AI Infrastructure Area:
     ✓ {KEY} (synced {time_ago})

   Last full refresh: {time}
   Cache: simulation-data/jira-cache/

   Commands:
     /jira refresh        - Refresh all
     /jira link <KEY>     - Link new initiative
     /jira context <KEY>  - Deep-dive
   ```
5. **Suggest refresh if stale:**
   ```
   Notice: {count} initiatives >24h old.
   Run /jira refresh?
   ```

---

## Error Handling

- **JIRA not accessible:** "Cannot connect to JIRA. Check Atlassian MCP config."
- **Not found:** "{KEY} not found in JIRA. Check key and permissions."
- **Permission denied:** "You don't have permission to access {KEY}."
- **Malformed key:** "Invalid format. Expected: PROJECT-123"
- **Missing cache dir:** Create automatically
- **Missing sync log:** Create empty structure

---

## Integration with Other Commands

- **`/act`**: Auto-refresh linked initiatives before showing action items (if cache >4h)
- **`/journal`**: Recognize JIRA keys, update linked initiatives
- **`/portfolio`**: Use cached JIRA data
- **`/prd`**: Run `/jira context` to fetch user stories

---

## Data Freshness

**Auto-refresh triggers:**
- `/act` and cache >4h old
- `/portfolio` and cache >4h old

**Manual refresh:**
- `/jira refresh`

**Staleness warnings:**
- >24h since last sync

**Never:**
- Auto-sync on every command (rate limits)
- Refresh without showing diff first

---

## Key Principles

✅ Agent READS from JIRA, never WRITES
✅ PM explicitly links (no auto-discovery in Phase 1)
✅ Agent can read deep context for intelligence
✅ project-state.md = PM context source of truth
✅ JIRA = engineering progress source of truth
✅ Always preserve PM context when refreshing
✅ Show diffs before updating
✅ Keep audit trail in sync log

Now execute the requested subcommand.
