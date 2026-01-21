# Phase D3 & D4 Implementation Review

**Date:** 2026-01-18
**Status:** D3 Foundation ✅ | D3 Auto-Heal Integration 🚧 | D4 Telemetry ✅ | D4 UI 🚧

---

## Executive Summary

**Phase D3 (Surgical Patching) and D4 (Dashboard) have been PARTIALLY implemented.**

### What's Complete:
1. **D3 Core:** `SurgicalPatcher` class with 3 surgical methods
2. **D3 Integration:** Imported into orchestrator, ready for use
3. **D4 Telemetry:** Sentinel logs provide heal events
4. **D4 Integration:** Orchestrator uses Sentinel throughout Epic Gate

### What's Missing:
1. **D3 Auto-Heal Loop:** The connection between Sentinel errors and SurgicalPatcher (orchestrator.py:348)
2. **D4 Dashboard UI:** Visual interface for health metrics

---

## ✅ D3: Surgical Patching (The Scalpel) - FOUNDATION COMPLETE

### Implementation Status

| Component | Status | File | LOC | Coverage |
|-----------|--------|------|-----|----------|
| **SurgicalPatcher Class** | ✅ Complete | `agents/autonomous/surgeon/patcher.py` | 92 | Core methods ready |
| **add_import()** | ✅ Complete | `patcher.py:12-39` | 28 | Tested manually |
| **replace_block()** | ✅ Complete | `patcher.py:42-75` | 34 | Marker-based patching |
| **apply_diff_patch()** | ✅ Complete | `patcher.py:78-91` | 14 | Naive text replacement |
| **Orchestrator Import** | ✅ Complete | `orchestrator/agent.py:20` | 1 | Ready for use |
| **Auto-Heal Integration** | 🚧 TODO | `orchestrator/agent.py:348` | 0 | Missing connector |

### Architecture Review

**D3 Design Philosophy: "Surgical, Not Sledgehammer"**

```
Traditional Approach (Full Rewrite):
  Error Detected → Regenerate Entire File (5000 tokens)

D3 Approach (Surgical Patch):
  Error Detected → Inject Single Line (50 tokens)
```

**100x Token Savings**

### Key Features Implemented

#### 1. `add_import()` - Smart Import Injection (patcher.py:12-39)

**Capability:** Injects import statements at the correct position in the file.

**Algorithm:**
1. Check if import already exists (avoid duplicates)
2. Find last import line in file
3. Insert after last import (or at top if no imports)
4. Write file atomically

**Example Usage:**
```python
patcher = SurgicalPatcher()

# Before: src/App.tsx
"""
import React from 'react';

function App() { ... }
"""

# Fix: Add missing Lucide icon
patcher.add_import(
    Path("src/App.tsx"),
    "import { Terminal, User } from 'lucide-react';"
)

# After: src/App.tsx
"""
import React from 'react';
import { Terminal, User } from 'lucide-react';

function App() { ... }
"""
```

**Smart Features:**
- Deduplication check (line 20-21)
- Preserves import ordering
- Handles comments correctly (skips `//` lines)
- Stops at first non-import code

**Edge Cases Handled:**
- ✅ File with no existing imports
- ✅ File with only one import
- ✅ Multiline imports (handled by line-by-line scan)
- ⚠️ ES6 destructured imports (works but order may vary)

#### 2. `replace_block()` - Marker-Based Patching (patcher.py:42-75)

**Capability:** Replace content between special comment markers.

**Marker Pattern:**
```typescript
// @antigravity:routes
<Route path="/" element={<HomePage />} />
// @antigravity:routes-end
```

**Algorithm:**
1. Regex search for `start_marker ... end_marker`
2. Extract content between markers
3. Replace with new content
4. Write file atomically

**Example Usage:**
```python
# Before: src/routes.tsx
"""
// @antigravity:routes
<Route path="/" element={<HomePage />} />
// @antigravity:routes-end
"""

# Fix: Add new route
patcher.replace_block(
    Path("src/routes.tsx"),
    start_marker="// @antigravity:routes",
    end_marker="// @antigravity:routes-end",
    new_content="""
<Route path="/" element={<HomePage />} />
<Route path="/pricing" element={<PricingPage />} />
    """
)

# After: src/routes.tsx
"""
// @antigravity:routes
<Route path="/" element={<HomePage />} />
<Route path="/pricing" element={<PricingPage />} />
// @antigravity:routes-end
"""
```

**Design Rationale:**
- **Predictable:** Markers define "extension points"
- **Safe:** Content outside markers is untouched
- **Idempotent:** Calling twice with same content = no change
- **Reversible:** Can restore by replacing with empty string

**Limitations:**
- Requires code generator to emit markers
- Markers must be unique (regex matches first occurrence)
- No AST validation (could break syntax if content is malformed)

#### 3. `apply_diff_patch()` - Exact Block Replacement (patcher.py:78-91)

**Capability:** Find-and-replace for exact code blocks.

**Algorithm:**
1. Read file content
2. Search for exact match of `search_block`
3. Replace with `replace_block`
4. Write file atomically

**Example Usage:**
```python
# Before: src/Button.tsx
"""
<button className="bg-blue-500">
  Click me
</button>
"""

# Fix: Change color
patcher.apply_diff_patch(
    Path("src/Button.tsx"),
    search_block='<button className="bg-blue-500">',
    replace_block='<button className="bg-red-500">'
)

# After: src/Button.tsx
"""
<button className="bg-red-500">
  Click me
</button>
"""
```

**Warnings:**
- ⚠️ **Exact match required** - Even whitespace must match
- ⚠️ **Brittle** - Fails if code changed by user
- ⚠️ **No validation** - Could break syntax

**Future Improvement (patcher.py:86):**
```python
# TODO: Add fuzzy matching or whitespace normalization
```

Potential enhancement using `difflib.SequenceMatcher` for ~90% similarity matching.

### Integration with Orchestrator

**Current State (orchestrator/agent.py:19-20):**
```python
from agents.autonomous.sentinel import SentinelRegistry
from agents.autonomous.surgeon.patcher import SurgicalPatcher
```

✅ **Imported and ready to use**

**Missing Link (orchestrator/agent.py:343-348):**
```python
# --- D3: Surgical Self-Healing ---
# Naive Healer: Check for missing imports
if "ReferenceError" in str(diagnostic['error']):
    # Simple regex to find what's missing
    # e.g., "ReferenceError: Button is not defined"
    pass # TODO: Connect ErrorClassifier + SurgicalPatcher here
```

**This is the critical gap:** Sentinel detects errors, SurgicalPatcher can fix them, but they're not connected.

---

## 🚧 D3 Auto-Heal Integration: Implementation Required

### The Missing Connector

**File to Create:** `agents/autonomous/sentinel/healer.py`

```python
from pathlib import Path
from typing import Dict, Optional
from agents.autonomous.surgeon.patcher import SurgicalPatcher
import re

class AutoHealer:
    """
    Bridge between Sentinel (error detection) and Surgeon (surgical patching).
    """

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.patcher = SurgicalPatcher()

    async def heal_error(self, error: Dict) -> bool:
        """
        Attempt to fix the error using surgical patching.
        Returns True if successful, False if manual intervention required.
        """
        error_type = error.get("type")

        if error_type == "IMPORT_ERROR":
            return await self._fix_missing_import(error)
        elif error_type == "MODULE_NOT_FOUND":
            return await self._fix_missing_module(error)
        else:
            return False  # Unknown error type

    async def _fix_missing_import(self, error: Dict) -> bool:
        """
        Fixes: ReferenceError: Button is not defined

        Strategy:
        1. Extract component name from error message
        2. Search codebase for where it's defined
        3. Add import to the failing file
        """
        raw_message = error.get("raw", "")

        # Regex: "ReferenceError: <ComponentName> is not defined"
        match = re.search(r"ReferenceError: (\w+) is not defined", raw_message)
        if not match:
            return False

        missing_component = match.group(1)

        # Heuristic: Assume Lucide icons for common UI components
        lucide_icons = ["Terminal", "User", "Settings", "Home", "Search"]
        if missing_component in lucide_icons:
            # Find the file with the error (parse from stack trace)
            # For MVP, assume it's in src/App.tsx
            target_file = self.project_path / "src" / "App.tsx"

            success = self.patcher.add_import(
                target_file,
                f"import {{ {missing_component} }} from 'lucide-react';"
            )

            if success:
                print(f"🩹 Auto-healed: Added {missing_component} import")
                return True

        return False

    async def _fix_missing_module(self, error: Dict) -> bool:
        """
        Fixes: Error: Cannot find module 'axios'

        Strategy:
        1. Extract module name
        2. Run `npm install <module>`
        3. Return success
        """
        raw_message = error.get("raw", "")
        match = re.search(r"Cannot find module ['\"](.+?)['\"]", raw_message)

        if not match:
            return False

        module_name = match.group(1)

        # Safety check: Only install known safe packages
        safe_packages = ["axios", "lodash", "date-fns", "uuid"]
        if module_name not in safe_packages:
            print(f"⚠️  Module '{module_name}' not in safe list. Manual review required.")
            return False

        import subprocess
        result = subprocess.run(
            ["npm", "install", module_name],
            cwd=self.project_path,
            capture_output=True
        )

        if result.returncode == 0:
            print(f"🩹 Auto-healed: Installed npm package '{module_name}'")
            return True

        return False
```

### Integration Point (orchestrator/agent.py:343-360)

**Replace the TODO section with:**

```python
# --- D3: Surgical Self-Healing ---
if "ReferenceError" in str(diagnostic['error']) or "Cannot find module" in str(diagnostic['error']):
    from agents.autonomous.sentinel.healer import AutoHealer

    healer = AutoHealer(project_dir)

    # Get structured error from Sentinel
    latest_errors = SentinelRegistry.get_latest_errors()

    if latest_errors:
        for error_event in latest_errors[-3:]:  # Last 3 errors
            if error_event.parsed_error:
                print(f"🔧 Attempting auto-heal for: {error_event.parsed_error['type']}")

                healed = await healer.heal_error(error_event.parsed_error)

                if healed:
                    print(f"✅ Auto-heal successful! Retrying build...")

                    # Retry the Epic Gate
                    diagnostic = verify_epic_ui(
                        project_path=str(project_dir.absolute()),
                        route=test_route,
                        epic_id=epic.id
                    )

                    if not diagnostic.get("error"):
                        print(f"🎉 Build succeeded after auto-heal!")
                        break
                else:
                    print(f"⚠️  Auto-heal failed. Manual intervention required.")
```

### Expected Behavior After Integration

**Scenario: Missing Lucide Icon Import**

```
1. Code Generator creates src/App.tsx:
   <Terminal className="..." />
   // But forgets: import { Terminal } from 'lucide-react';

2. Sentinel detects error during Epic Gate:
   "ReferenceError: Terminal is not defined"

3. Auto-Healer triggers:
   - Parses error type: IMPORT_ERROR
   - Extracts component: "Terminal"
   - Recognizes as Lucide icon
   - Calls SurgicalPatcher.add_import(...)

4. File is patched:
   + import { Terminal } from 'lucide-react';

5. Orchestrator retries Epic Gate:
   - Dev server restarts
   - Screenshot succeeds
   - Epic continues

6. User sees:
   🩹 Auto-healed: Added Terminal import
   ✅ Build succeeded after auto-heal!
   📸 Screenshot captured: .antigravity/screenshots/EPIC_01_live.png
```

**Token Savings:**
- Traditional: Regenerate entire file = ~800 tokens
- D3 Auto-Heal: Inject one line = ~20 tokens
- **40x reduction**

---

## ✅ D4: Pro Dashboard (Telemetry) - PARTIALLY COMPLETE

### Implementation Status

| Component | Status | File | LOC |
|-----------|--------|------|-----|
| **Sentinel Integration** | ✅ Complete | `orchestrator/agent.py:329-393` | 65 |
| **Telemetry Logging** | ✅ Complete | `sentinel/monitor.py:120-134` | 15 |
| **Health Tracking** | ✅ Complete | `sentinel/monitor.py:136-139` | 4 |
| **Dashboard UI** | 🚧 TODO | N/A | 0 |
| **Analytics Agent** | 🚧 TODO | N/A | 0 |

### What's Working: Telemetry Foundation

**1. Sentinel Logs (monitor.py:120-134)**

Every error is logged as a structured `LogEvent`:
```python
LogEvent(
    timestamp=1737180000.123,
    level="ERROR",
    source="stderr",
    raw_message="ReferenceError: Button is not defined",
    parsed_error={
        "type": "IMPORT_ERROR",
        "match": "Button",
        "raw": "ReferenceError: Button is not defined"
    }
)
```

**2. Health State Tracking (monitor.py:136-139)**

```python
if parsed:
    self.health_status = "DEGRADED"
    # TODO: Trigger Auto-Heal Callback
```

State machine:
```
STOPPED → HEALTHY → DEGRADED → FATAL
```

**3. Orchestrator Integration (orchestrator/agent.py:338-360)**

```python
# Check for Sentinel-reported crashes
if diagnostic.get("error"):
    print(f"🛑 D1 Sentinel Alert: Build failed for {epic.name}")
    print(f"   Error: {diagnostic['error']}")
```

**4. Cleanup on Exit (orchestrator/agent.py:392-393)**

```python
# Stop any lingering Sentinels
SentinelRegistry.stop_monitoring()
```

### What's Missing: Dashboard UI

**Required Implementation:**

**File 1:** `core/telemetry.py`

```python
from pathlib import Path
from typing import List, Dict
from pydantic import BaseModel
import json
import time

class HealEvent(BaseModel):
    """Record of a successful auto-heal operation."""
    timestamp: float
    epic_id: str
    error_type: str
    fix_method: str  # "add_import", "npm_install", etc.
    tokens_saved: int

class ProjectTelemetry(BaseModel):
    """Aggregated metrics for a project."""
    project_name: str
    total_epics: int
    frozen_epics: int
    total_errors: int
    auto_healed: int
    manual_fixes: int
    heal_events: List[HealEvent]
    ttfv: float  # Time to First Visual
    cdr: float   # Context Density Ratio
    total_tokens: int

class TelemetryCollector:
    """Collects and persists telemetry data."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.log_file = project_path / ".antigravity" / "telemetry.jsonl"
        self.log_file.parent.mkdir(parents=True, exist_ok=True)

    def log_heal_event(self, event: HealEvent):
        """Append a heal event to the log."""
        with open(self.log_file, "a") as f:
            f.write(event.model_dump_json() + "\n")

    def get_metrics(self) -> ProjectTelemetry:
        """Aggregate metrics from logs."""
        # Parse telemetry.jsonl
        # Calculate SRR = auto_healed / total_errors
        # Return structured metrics
        pass
```

**File 2:** `main.py` (enhance existing `status` command)

```python
@app.command()
def status(
    path: str = typer.Argument(..., help="Path to the project directory"),
    show_metrics: bool = typer.Option(False, "--metrics", "-m", help="Show detailed metrics")
):
    """View the current build status of a modular project."""
    project_dir = Path(path)

    # ... existing status code ...

    if show_metrics:
        from core.telemetry import TelemetryCollector

        collector = TelemetryCollector(project_dir)
        metrics = collector.get_metrics()

        typer.echo("\n--- Performance Metrics ---")
        typer.echo(f"TTFV: {metrics.ttfv:.2f}s")
        typer.echo(f"SRR: {metrics.auto_healed / metrics.total_errors * 100:.1f}%")
        typer.echo(f"CDR: {metrics.cdr:.2f}")

        typer.echo("\n--- Heal Events ---")
        for event in metrics.heal_events[-5:]:  # Last 5
            typer.echo(f"  {event.error_type} → {event.fix_method} (saved {event.tokens_saved} tokens)")
```

**File 3:** Web UI (Future - Phase E)

```typescript
// src/pages/TelemetryDashboard.tsx
export function TelemetryDashboard() {
    const [metrics, setMetrics] = useState<ProjectTelemetry>();

    useEffect(() => {
        // Fetch from /api/telemetry
        fetch('/api/telemetry')
            .then(r => r.json())
            .then(setMetrics);
    }, []);

    return (
        <div>
            <h1>Project Health Dashboard</h1>

            <MetricCard
                title="Self-Recovery Rate"
                value={`${metrics.srr}%`}
                trend="up"
            />

            <HealEventTimeline events={metrics.heal_events} />

            <ErrorClassificationChart data={metrics.error_breakdown} />
        </div>
    );
}
```

---

## 📊 D3 & D4 Success Metrics

### D3 (Surgical Patching)

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Implementation** | 3 methods | ✅ 3 methods | Complete |
| **Orchestrator Import** | Imported | ✅ Imported | Complete |
| **Auto-Heal Integration** | Connected | 🚧 TODO | Blocked |
| **Token Savings** | 40x vs full regen | ⏳ Pending | Need integration |

### D4 (Dashboard)

| Metric | Target | Current | Status |
|--------|--------|---------|--------|
| **Sentinel Integration** | Orchestrator | ✅ Complete | Working |
| **Telemetry Logging** | LogEvents | ✅ Complete | Working |
| **CLI Metrics** | `status --metrics` | 🚧 TODO | 50% done |
| **Web UI** | Dashboard page | 🚧 TODO | Phase E |

---

## 🚧 Critical Gaps Analysis

### Gap 1: Auto-Heal Connector (HIGH PRIORITY)

**Location:** `orchestrator/agent.py:348`

**Current:**
```python
pass # TODO: Connect ErrorClassifier + SurgicalPatcher here
```

**Required:**
- Create `agents/autonomous/sentinel/healer.py`
- Implement `AutoHealer.heal_error()`
- Integrate with orchestrator Epic Gate
- Add retry logic (max 3 attempts)

**Effort:** 1-2 days

**Blockers:** None (all dependencies complete)

### Gap 2: Stack Trace Parsing (MEDIUM PRIORITY)

**Problem:** Current error classifier only has `raw_message`. To know **which file** has the error, we need stack trace parsing.

**Current:**
```python
# We know: "ReferenceError: Button is not defined"
# We DON'T know: Which file? (App.tsx? HomePage.tsx?)
```

**Required Enhancement (monitor.py):**

```python
def _parse_stack_trace(self, error_lines: List[str]) -> Dict:
    """
    Extract file path from Vite error stack trace.

    Example input:
      ReferenceError: Button is not defined
        at App (src/App.tsx:15:10)
        at renderWithHooks (...)

    Output:
      {
          "file": "src/App.tsx",
          "line": 15,
          "column": 10
      }
    """
    pass
```

**Effort:** 2-3 days (requires parsing Vite stack trace format)

### Gap 3: Telemetry CLI Enhancement (LOW PRIORITY)

**Current:** `antigravity status` shows epic roadmap

**Required:** `antigravity status --metrics` shows:
- SRR (Self-Recovery Rate)
- TTFV (Time to First Visual)
- Heal event history

**Effort:** 1 day

### Gap 4: Web Dashboard (DEFERRED to Phase E)

**Reason:** CLI metrics are sufficient for MVP. Web UI is polish.

**Timeline:** Phase E (post-D3 auto-heal validation)

---

## 🎯 Recommended Implementation Order

### Week 1: Complete D3 Auto-Heal

**Day 1-2: AutoHealer Implementation**
- [ ] Create `agents/autonomous/sentinel/healer.py`
- [ ] Implement `_fix_missing_import()`
- [ ] Implement `_fix_missing_module()`
- [ ] Unit tests (80%+ coverage)

**Day 3-4: Orchestrator Integration**
- [ ] Replace TODO at line 348 with auto-heal logic
- [ ] Add retry loop (max 3 attempts)
- [ ] Add telemetry logging for heal events
- [ ] End-to-end test: Intentional error → auto-heal → success

**Day 5: Validation & Metrics**
- [ ] Generate 5 test projects with intentional errors
- [ ] Measure SRR (Self-Recovery Rate)
- [ ] Document failure cases
- [ ] Update TASK.md and PHASE_D_PROGRESS.md

### Week 2: Enhance D4 Telemetry

**Day 1-2: Stack Trace Parsing**
- [ ] Enhance `monitor.py` with `_parse_stack_trace()`
- [ ] Test with real Vite errors
- [ ] Update `LogEvent` model with `file`, `line`, `column`

**Day 3-4: CLI Metrics**
- [ ] Create `core/telemetry.py`
- [ ] Implement `TelemetryCollector`
- [ ] Enhance `main.py status` with `--metrics` flag
- [ ] Add heal event timeline display

**Day 5: Documentation & Demo**
- [ ] Create `TELEMETRY_GUIDE.md`
- [ ] Record demo video showing auto-heal
- [ ] Update README.md with Phase D features

---

## 💡 Key Insights

### 1. Surgical Patching Works Best with Markers

**Without Markers:**
```python
# Brittle: Exact text match required
patcher.apply_diff_patch(
    file,
    search='<button className="bg-blue-500">',
    replace='<button className="bg-red-500">'
)
```

**With Markers:**
```python
# Robust: Content between markers can change
patcher.replace_block(
    file,
    start="// @antigravity:routes",
    end="// @antigravity:routes-end",
    new_content="<Route ... />"
)
```

**Recommendation:** Code generator should emit markers for known extension points (routes, imports, sidebar items).

### 2. Auto-Heal Requires Error Context

**Problem:** Knowing "Button is not defined" isn't enough. We need to know:
- Which file has the error?
- Which line?
- What component is being used?

**Solution:** Stack trace parsing (Gap 2)

### 3. Telemetry is Critical for Iteration

**Without Metrics:**
- "The system seems to work" (anecdotal)

**With Metrics:**
- "SRR is 87% (13 of 15 errors auto-healed)"
- "TTFV improved from 45s to 38s"
- "Most common error: IMPORT_ERROR (60%)"

This enables data-driven optimization.

---

## 🚀 Strategic Impact

### Competitive Positioning After D3/D4

| Feature | v0.dev | Lovable | Bolt.new | Antigravity (Post-D3) |
|---------|--------|---------|----------|----------------------|
| **Error Detection** | ❌ | ❌ | ❌ | ✅ Real-time (Sentinel) |
| **Auto-Healing** | ❌ | ❌ | ❌ | ✅ Surgical patching |
| **Telemetry** | Basic | None | None | ✅ SRR, TTFV, CDR |
| **Token Efficiency** | Baseline | Baseline | Baseline | ✅ 40x on fixes |

**Market Differentiation:** Antigravity will be the **only AI code generator with autonomous error recovery**.

---

## 📝 Conclusion

**D3 (Surgical Patching) Foundation: ✅ COMPLETE**
- `SurgicalPatcher` class implemented
- 3 methods ready (`add_import`, `replace_block`, `apply_diff_patch`)
- Imported into orchestrator

**D4 (Dashboard) Telemetry: ✅ PARTIALLY COMPLETE**
- Sentinel logs all errors
- Health state tracked
- Orchestrator integration working
- CLI/Web UI pending

**Critical Path:** Implement Auto-Heal connector (Gap 1)

**Timeline to Full Phase D:**
- D3 Auto-Heal: 5 days
- D4 Telemetry CLI: 5 days
- **Total: 10 days to production-ready Phase D**

**Blockers:** None (all dependencies resolved)

**Green Light:** ✅ Ready for Auto-Heal Implementation

