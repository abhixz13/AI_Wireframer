# Autonomous Core Branch

This branch is dedicated to evolving the AI_Wireframer into an **Autonomous, Self-Healing Generation System**.

## 🎯 Objectives

1.  **Closed-Loop Verification**: Integrate Playwright to visually verify every "Epic" build before freezing.
2.  **Autonomous SRE**: Implement a supervising agent that monitors Vite dev server logs and automatically applies surgical patches to fix runtime errors (e.g., missing imports, syntax errors).
3.  **Visual QA Gate**: Use Vision LLMs to compare rendered UI screenshots against the original design specifications.
4.  **Surgical Repair**: Transition from full-file regeneration to line-specific patching for faster, cheaper, and more precise "healing."

## 🚀 Roadmap

- [ ] **Phase 1**: Integrate `tools/demo_agent.py` into the main `Orchestrator` loop.
- [ ] **Phase 2**: Add `DevServerMonitor` to capture and parse CLI errors from `npm run dev`.
- [ ] **Phase 3**: Implement the `SupervisorAgent` to handle automated feedback loops.
- [ ] **Phase 4**: Expose as a stateless API for standalone production use.
