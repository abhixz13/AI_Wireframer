Purpose: High-level product and technical planning for Antigravity Prototype Builder.

Use this file together with:
- PRD.md for product goals, scope, and phases.
- TECH_SPEC.md for detailed architecture, agents, and stack.
- TASK.md for execution and implementation tracking.

Guidelines:
- Align all new work with the Phase 1 MVP defined in PRD.md.
- Use TECH_SPEC.md as the single source of truth for architecture decisions.
- Keep Phase 1 focused on a usable, local text-to-prototype and screenshot-to-prototype flow.

Prompt to AI: "Use PRD.md, TECH_SPEC.md, and PLANNING.md as the primary planning references before proposing changes."

---

## Architecture Decision Rationale

### Why Agent-Based Architecture with PydanticAI?

**Problem:** Converting text/screenshots to production-ready React code requires multiple specialized capabilities:
- Natural language understanding (parsing feature descriptions)
- Computer vision (screenshot layout analysis)
- Design systems knowledge (component patterns, styling)
- Code generation (React/TypeScript/Tailwind)
- Quality validation (type checking, build verification)

**Solution:** Specialized PydanticAI agents with type-safe orchestration.

**Why PydanticAI over LangGraph/CrewAI:**
1. **Type Safety** - Pydantic models ensure data integrity between agents
2. **Simplicity** - No complex state machines needed for sequential pipeline
3. **Built-in Retry Logic** - Native support for LLM timeouts and fallbacks
4. **Lightweight** - Minimal dependencies, fast execution
5. **Seamless Integration** - Already using Pydantic for data models

**Benefits:**
1. **Specialization** - Each agent leverages optimal LLM model for its task
   - Vision: Claude 3.5 Sonnet + Gemini 2.0 Flash (ensemble for accuracy)
   - Code Gen: Claude Sonnet 4.5 (best code quality)
   - Planning: Claude Haiku (cost optimization for simple tasks)

2. **Maintainability** - Each agent is <500 lines, easy to understand/test/improve

3. **Type Safety** - Pydantic validation prevents data corruption between pipeline stages

4. **Iteration** - Can improve individual agents without touching orchestration logic

### Why Multi-Step Screenshot Analysis?

**Problem:** Single-shot vision-to-code often produces:
- Incorrect spacing/layout hierarchy
- Missing or wrong component types
- Poor color/typography extraction

**Solution:** 3-step iterative refinement (TECH_SPEC.md §2.2, Vision Agent):
1. **Layout Pass** - Extract grid structure, spacing, positioning
2. **Component Pass** - Identify UI elements, interactions, states
3. **Styling Pass** - Extract colors, fonts, shadows, borders

**Benefits:**
- Each step has focused prompt optimization
- Errors in early steps can be corrected in later steps
- Ensemble approach (Claude + Gemini) leverages complementary strengths
- Visual regression testing provides clear success metric (>80% similarity target)

### Why Vite + React + TypeScript?

**Alternatives Considered:** Next.js, Create React App, plain HTML/CSS

**Decision:** Vite + React 18 + TypeScript + Tailwind CSS

**Rationale:**
- **Vite**: Fastest dev server, modern tooling, small bundle sizes
- **React 18**: Industry standard, huge ecosystem, concurrent rendering
- **TypeScript**: Type safety catches errors at build time (critical for generated code)
- **Tailwind**: Utility-first CSS perfect for programmatic generation (no custom CSS files)

### Why ReactFlow Integration?

**Use Cases:** Many prototype ideas involve node-based UIs:
- Workflow builders
- Flowchart editors
- System architecture diagrams
- Mind mapping tools

**Decision:** First-class ReactFlow support in Code Generator Agent

**Rationale:**
- Best-in-class library for drag-and-drop node UIs
- Handles complex interactions out of the box
- Extensible custom node system
- Aligns with target builder/PM/engineer audience

---

## Agent Responsibilities Summary

### Orchestrator Agent
**Role:** Traffic controller and workflow coordinator
**Inputs:** User text description OR screenshot path
**Outputs:** Complete generated project path
**Key Decisions:**
- Which agents to invoke and in what order
- Error recovery and retry strategies
- Final project assembly

### Planning Agent
**Role:** Requirements analyzer and architecture planner
**Inputs:** Natural language feature description
**Outputs:** Structured JSON plan (pages, routes, components, dependencies)
**LLM:** Claude Haiku (cost-optimized)
**Key Decisions:**
- Page/route structure
- Component hierarchy and composition
- Navigation patterns

### Vision Agent
**Role:** Screenshot analyzer using multi-step approach
**Inputs:** Screenshot image file
**Outputs:** Detailed wireframe specification with visual attributes
**LLMs:** Claude 3.5 Sonnet (primary) + Gemini 2.0 Flash (ensemble)
**Key Decisions:**
- Layout system (grid vs flex vs absolute)
- Component identification (button vs link, input type, card structure)
- Visual styling extraction (colors, fonts, spacing)

### Component Design Agent
**Role:** React architecture designer
**Inputs:** Wireframe spec OR structured plan
**Outputs:** Component specifications (props, state, types, styling)
**LLM:** GPT-4 or Claude 3.5 Sonnet
**Key Decisions:**
- Component granularity (when to split into smaller components)
- Props interface design
- State management strategy (local vs context vs Zustand)
- ReactFlow node/edge structure for drag-and-drop UIs

### Code Generator Agent
**Role:** React/TypeScript code writer
**Inputs:** Component specifications
**Outputs:** Complete Vite project with files
**LLM:** Claude Sonnet 4.5 (best code quality)
**Key Decisions:**
- File naming and organization
- Import structure
- TypeScript type definitions
- Tailwind class selection
- Mock data generation

### Validation Agent
**Role:** Quality assurance and correctness checker
**Inputs:** Generated project files
**Outputs:** Validation report (pass/fail, error details)
**Tools:** ESLint, TypeScript compiler, Playwright
**Key Decisions:**
- Syntax validation
- Type checking (strict mode)
- Build success verification
- Visual regression testing (compare screenshot to rendered output)

---

## Data Flow Overview

### Text-to-Prototype Flow
```
User Input (Text)
    ↓
Orchestrator (parse input, determine plan)
    ↓
Planning Agent (create page/component structure)
    ↓
Component Design Agent (design React architecture)
    ↓
Code Generator Agent (write Vite + React + TypeScript code)
    ↓
Validation Agent (type check, build, test)
    ↓
Output: output/<project-name>/ directory
```

**Timeline Target:** <10 minutes for complex multi-page apps

### Screenshot-to-Prototype Flow
```
User Input (Screenshot)
    ↓
Orchestrator (route to vision pipeline)
    ↓
Vision Agent - Step 1: Layout Extraction
    ↓ (Grid structure, spacing, hierarchy)
Vision Agent - Step 2: Component Identification
    ↓ (Buttons, inputs, cards, navigation)
Vision Agent - Step 3: Visual Refinement
    ↓ (Colors, typography, shadows, borders)
Component Design Agent (map wireframe → React components)
    ↓
Code Generator Agent (implement components)
    ↓
Validation Agent (visual regression test: >80% similarity)
    ↓
Output: output/<project-name>/ directory
```

**Timeline Target:** <10 minutes including multi-step analysis
**Accuracy Target:** >80% visual similarity (measured via Playwright pixel diff)

---

## Technical Constraints

### Local Execution
**Constraint:** Must run entirely on local MacBook
**Implications:**
- No cloud deployment dependencies
- Local file system for all generated code
- SQLite for metadata storage (no hosted database)

### API Cost Optimization
**Constraint:** Minimize LLM API costs
**Strategy:**
- Use smaller models where possible (Haiku for planning, Haiku for orchestration)
- Reserve expensive models (Sonnet 4.5) for code generation only
- Cache LLM responses for identical inputs
- 60-second timeout per LLM call to prevent runaway costs

### File Size Limit
**Constraint:** No single file >500 lines
**Enforcement:** Pre-commit hooks + code review
**Rationale:** Maintainability, testability, cognitive load
**Solution:** Split into submodules when approaching limit

### Response Time
**Constraint:** LLM calls must timeout after 60 seconds
**Fallback:** Retry with exponential backoff (3 attempts)
**Secondary Fallback:** Switch to alternative model if primary fails

### Memory Management
**Constraint:** Keep agent state minimal
**Rationale:** Support concurrent requests, reduce memory footprint
**Strategy:** Pass state as lightweight dicts, avoid storing large objects

---

## Phase 1 MVP Boundaries

### ✅ IN SCOPE (Phase 1)
- Text-to-prototype: Multi-page React apps with routing
- Screenshot-to-code: Single screen or simple multi-page app
- ReactFlow integration: Node-based UI generation
- Agent orchestration framework with error recovery
- Vite + React + TypeScript + Tailwind generation
- Basic validation: syntax, types, build success
- CLI entry points (`antigravity new-from-text`, `antigravity new-from-screenshot`)
- Local file system output only

### ❌ OUT OF SCOPE (Phase 1 - Deferred to Phase 2)
- Visual drag-and-drop editor for post-generation tweaks
- Code export UI (ZIP download, clipboard copy)
- Advanced styling themes (Material, Chakra, shadcn/ui)
- Database integration and API endpoint generation
- Natural-language editing of existing code
- Real-time collaboration
- Version control integration
- Production deployment automation

**Phase 1 Success Criteria:**
1. Time to first prototype: <10 minutes for most inputs
2. Build quality: >95% of generated projects compile without manual fixes
3. Visual accuracy (screenshots): >80% similarity score
4. Personal adoption: Used regularly by maintainer for real feature prototyping

---

## Development Workflow Reminders

1. **Read this file (PLANNING.md) at conversation start** to understand architectural context
2. **Check TASK.md before starting work** to understand current sprint
3. **Reference TECH_SPEC.md for implementation details** (agent specs, data models, API signatures)
4. **Reference PRD.md for product scope** (what's in/out of Phase 1)
5. **Update TASK.md immediately after completing tasks** and when discovering new work
6. **Never create files >500 lines** - split into submodules proactively
7. **Write tests for all agent tool functions** (>80% coverage target)

---

## Coordination Pattern: Why Async Functions Instead of Message Buses?

### Comparison: Message Bus vs Sequential Async Functions

| Aspect | Message Bus (LangGraph/CrewAI) | Async Functions (PydanticAI) |
|--------|-------------------------------|-------------------------------|
| **Control Flow** | Implicit (event subscriptions) | Explicit (top-to-bottom code) |
| **Debugging** | Hard (async event logs scattered) | Easy (linear stack traces) |
| **Type Safety** | Weak (events pass `Dict[str, Any]`) | Strong (Pydantic models enforced) |
| **State Management** | Shared mutable state | Immutable data passed as params |
| **Complexity** | High (event handlers, subscriptions) | Low (just function calls) |
| **Best For** | Parallel agents, dynamic workflows | Sequential pipelines (our use case) |

### Example: Message Bus Pattern (What We're Avoiding)

```python
# ❌ Complex event-driven coordination
message_bus = MessageBus()

# Agents subscribe to events
@message_bus.subscribe("planning_complete")
def on_planning_done(event):
    vision_agent.run(event.data)

@message_bus.subscribe("vision_complete")
def on_vision_done(event):
    code_gen_agent.run(event.data)

# Orchestrator publishes events
message_bus.publish("planning_complete", plan_data)
# Now wait for async event handlers to fire...
# Hard to debug: which handler ran? what order? where did it fail?
```

**Problems:**
1. **Implicit execution order** - Can't tell from reading code what happens after what
2. **Debugging nightmare** - Stack traces show event loop, not agent chain
3. **Type safety lost** - Events are weakly typed dictionaries
4. **Unnecessary complexity** - Our pipeline is linear: Plan → Vision → Design → Code → Validate

### Example: Clean Async Functions (Our Approach)

```python
# ✅ Explicit, sequential, type-safe
async def orchestrator(user_input: str) -> ProjectOutput:
    """
    Clear execution order, strong types, easy debugging.
    Stack traces show exact agent call chain.
    """
    # Step 1: Planning (Haiku - cost optimized)
    print("[1/5] Planning project structure...")
    plan: ProjectPlan = await planning_agent.run(user_input)

    # Step 2: Vision (if screenshot provided)
    print("[2/5] Analyzing visual layout...")
    wireframe: WireframeSpec = await vision_agent.run(plan.model_dump_json())

    # Step 3: Component Design
    print("[3/5] Designing React components...")
    components: ComponentSpec = await component_design_agent.run(wireframe)

    # Step 4: Code Generation (Sonnet 4.5 - quality)
    print("[4/5] Generating TypeScript code...")
    project: ProjectOutput = await code_gen_agent.run(components)

    # Step 5: Validation
    print("[5/5] Validating build...")
    validation = await validation_agent.run(project.project_path)

    return project
```

**Benefits:**
1. **Read top-to-bottom** - Execution order is obvious
2. **Type-safe** - `plan: ProjectPlan` catches type errors at compile time
3. **Debuggable** - Stack trace shows: `orchestrator → planning_agent.run → LLM call`
4. **Simple** - No event subscriptions, no hidden state

### When Would You Need Message Buses?

**Use message buses when:**
- ✅ Running agents **in parallel** (e.g., 5 vision models analyze screenshot simultaneously)
- ✅ Agents are **long-running** (e.g., listening for webhook events)
- ✅ **Dynamic workflows** (next agent depends on runtime conditions)

**Our system characteristics:**
- ❌ Agents run **sequentially** (Plan → Vision → Design → Code → Validate)
- ❌ Each agent completes in <60 seconds
- ❌ Workflow is **fixed** (same pipeline every time)

**Verdict:** Message buses add complexity with zero benefit for our use case.

### Cost Implications

**Token waste with message bus:**
```python
# Event 1: "planning_complete" (serializes entire plan)
message_bus.publish("planning_complete", plan_dict)  # 2000 tokens

# Event 2: "vision_complete" (serializes plan + wireframe)
message_bus.publish("vision_complete", {
    "plan": plan_dict,      # 2000 tokens (duplicate!)
    "wireframe": wireframe  # 3000 tokens
})  # Total: 5000 tokens

# Each event carries full context → token bloat
```

**Efficient async functions:**
```python
# Pass only what's needed
plan = await planning_agent.run(user_input)  # 500 tokens in, 2000 out
wireframe = await vision_agent.run(plan.model_dump_json())  # Only plan passed
# No duplicate serialization, minimal token usage
```

---

## Common Pitfalls to Avoid

### ❌ Anti-Pattern: Direct Agent-to-Agent Calls
Agents should NOT call other agents directly. Use orchestrator coordination.

### ❌ Anti-Pattern: Large Monolithic Files
Split files approaching 500 lines into logical submodules.

### ❌ Anti-Pattern: Missing Error Handling
All LLM calls MUST have retry logic with exponential backoff.

### ❌ Anti-Pattern: Hardcoded Model Names
Use constants from config.py for model selection (enables A/B testing).

### ❌ Anti-Pattern: Skipping Tests
Every function in `tools.py` must have corresponding unit tests.

---

**End of Planning Document**
