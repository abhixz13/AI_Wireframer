### 🏗️ Antigravity Prototype Builder
AI-powered multi-agent system converting text descriptions and screenshots into production-ready React prototypes.

**Tech Stack:**
- Backend: Python 3.11+, PydanticAI, Pydantic V2, Anthropic SDK, Google AI SDK
- Frontend: Node.js 20+, Vite, React 18, React Router v6, ReactFlow, Tailwind CSS
- Testing: Pytest (backend), Vitest (frontend)
- Validation: TypeScript, ESLint, Playwright

**Quick Start:**
- Backend tests: `pytest tests/`
- Frontend dev: `cd output/<project> && npm run dev`
- Build validation: `npm run build`

**Architecture:**
Agent directory structure (each agent = specialized AI worker):
```
agents/<agent_name>/
├── agent.py     # Main agent logic & execution
├── tools.py     # Callable functions for agent actions
└── prompts.py   # System prompts as Python strings
```

Keep Python files under 500 lines (split into submodules when approaching limit).

**Essential Reading:**
- `PRD.md` - Product goals, target users, phase definitions
- `TECH_SPEC.md` - Complete architecture, agent specs, data models, tech decisions
- `PLANNING.md` - High-level architectural guidance (read at conversation start)
- `TASK.md` - Current work tracking (check before starting tasks, update when discovering new work)
- `.claude/rules/` - Topic-specific guidance (auto-loaded when relevant)

**Workflow:**
1. Read PLANNING.md at conversation start
2. Check TASK.md before starting work
3. Mark tasks complete in TASK.md immediately after finishing
4. Add discovered tasks to "Discovered During Work" section
5. Never delete/overwrite code unless explicitly instructed or task is in TASK.md
