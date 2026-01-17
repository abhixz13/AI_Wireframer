# Antigravity Prototype Builder – Product Requirements Document (PRD)

## 1. Product Summary

Antigravity Prototype Builder is a local, AI-powered tool that converts text descriptions and screenshots into working React prototypes. It is designed for individual builders (founders, PMs, engineers) who want to rapidly explore product flows without relying on SaaS tools like MagicPatterns, Lovable, or Figma.

Phase 1 focuses on generating multi-page React apps from text and screenshots, with basic adjustment capabilities, while keeping setup simple and fully local.

## 2. Target Users & Use Cases

### 2.1 Target Users

- Indie builders and founders who want to quickly validate product ideas.
- PMs and tech leads who want interactive flows instead of static design files.
- Full-stack/frontend engineers who want to skip boilerplate setup and start from a working React codebase.

### 2.2 Primary Use Cases (Phase 1)

1. Text-to-Prototype (Core)  
   User writes a short description of an app or feature. The system generates a multi-page React prototype with routing, basic layout, and dummy data.

2. Screenshot-to-Prototype (Core)  
   User provides a screenshot of an existing UI. The system generates a React page (or small multi-page app) that approximates layout and main components with Tailwind styling.

3. Prototype Iteration (Minimal for Phase 1)  
   User refines the text description and re-runs the flow to get an updated prototype. Full live diff editing is out of scope for Phase 1.

## 3. Value Proposition

- No subscriptions or lock-in: all code is generated locally as a standard Vite + React + TypeScript project.
- Speed: go from idea or screenshot to a runnable prototype in minutes.
- Quality: output is structured, type-safe React code suitable as a starting point for real features.

## 4. Scope and Phasing

### 4.1 Phase 1 – MVP (Build & Use for Real Feature Prototyping)

Goals:

- A single-user, local tool that can reliably:
  - Generate a multi-page React prototype from a text description.
  - Generate a React page (or simple app) from a screenshot.
  - Let the user run and inspect the generated app immediately.

In-scope functional requirements:

- Text input → planning → code generation → Vite project on disk.
- Screenshot input → layout analysis → component mapping → code generation.
- Generated app characteristics:
  - Vite + React 18 + TypeScript.
  - React Router v6 for routing.
  - Tailwind CSS for layout and styling.
  - Simple mock data for tables/lists where appropriate.
- Minimum agents:
  - Orchestrator Agent.
  - Planning Agent.
  - Vision Agent (basic layout + component detection).
  - Component Design Agent.
  - Code Generator Agent.
  - Validation Agent (build + basic checks).
- Execution and setup:
  - Runs on a local MacBook.
  - Uses cloud LLM APIs (e.g., Claude, Gemini) but requires no SaaS prototyping tools.
  - Single command to start a CLI or minimal UI for flows and to show where the generated project lives.

Explicitly out of scope for Phase 1:

- Rich visual drag-and-drop editor.
- Full ReactFlow-based visual builder.
- Advanced visual regression testing.
- Telemetry dashboards and metrics UI.
- Natural-language editing of existing code.

### 4.2 Phase 2 – Enhancements (Post-MVP)

- Visual drag-and-drop editor (potentially ReactFlow-based).
- Code export UX (ZIP download, clipboard).
- Theme and component library support.
- Visual regression tests and more robust validation.
- Natural-language edits on existing code and diff views.
- Telemetry and metrics collection with an optional dashboard.

## 5. User Experience (Phase 1)

Entry points:

- CLI (minimum requirement), for example:
  - `antigravity new-from-text`
  - `antigravity new-from-screenshot`
- Optional minimal local web UI with:
  - A form to paste description or upload screenshot.
  - A button to trigger generation.
  - Clear instructions on how to run the generated project.

Example text-to-prototype flow:

1. User runs the text flow and provides app name and description.  
2. System plans pages/routes/components and generates a project.  
3. User gets a project path and commands to run it.

Example screenshot-to-prototype flow:

1. User runs the screenshot flow and provides an image path.  
2. System extracts layout and components, then generates code.  
3. User gets a project path and commands to run it.

## 6. Non-Functional Requirements

- Local-first: all generated code and logs stored locally.
- Performance:
  - Text-to-prototype: target <10 minutes for a usable draft.
  - Screenshot-to-prototype: similar bound for a single screen.
- Reliability:
  - Clear failure messages when LLM/API calls fail.
  - Avoid silent partial writes.
- Maintainability:
  - Keep files under ~500 lines where possible.
  - Basic automated tests for core agent tools.

## 7. Success Metrics (Phase 1)

- Time to first prototype: majority of runs succeed with a runnable project in under 10 minutes.
- Build quality: most generated projects compile without manual fixes.
- Adoption in personal workflow: used regularly to sketch real product features.

## 8. Dependencies & Constraints

- Network access to LLM APIs.
- Local Node.js and Python environments.
- No reliance on hosted design tools; screenshots are the only external design input.

