# Antigravity Orchestrator (v0.3.0) 🚀
*A Stateful Modular AI system for building production-grade React prototypes with Zero-Regressions.*

## 🎯 Overview
Antigravity is a "Tesla Model X" for AI software engineering. It moves beyond simple one-shot prompts to a **Stateful Modular Synthesis (Plan C)** architecture. It decomposes complex app requests into independent, frozen "Epics," allowing for massive scale without the hallucinations common in traditional AI tools.

---

## 🛠️ Setup Instructions

**Prerequisites:** 
- Python 3.11+ (Python 3.12+ recommended)
- Node.js & npm (for running the generated prototypes)
- Playwright (for automated visual verification)

```bash
# 1. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. Setup Browser Automation (for Plan C Verification)
playwright install chromium

# 4. Configure API keys
# Copy the example and add your OPENAI_API_KEY and GOOGLE_AI_API_KEY
cp .env.example .env
```

---

## 🎮 Command Guide & Feature Choices

Antigravity operates on three distinct "Plans" depending on your need for speed vs. reliability.

### 🏁 Choice 1: Plan C (Stateful Modular Synthesis) - *Recommended*
Best for complex, multi-page applications. Uses "Epics" to build your app slice-by-slice.

```bash
# Start a new modular project
# --modular/-m enables Plan C
python main.py new "A Crypto Portfolio Tracker with Analytics and Settings" --modular

# Build-Epic Gate: The system will pause and show you a screenshot 
# of each module before 'freezing' it.
# Use -v to skip visual validation for fully autonomous builds.
python main.py new "..." --modular --skip-validation
```

### 🏁 Choice 2: Plan B (Preview-First)
Best for rapid experimentation and UI layout tweaking.

```bash
# Generates a 5-second HTML blueprint for refinement before writing code
python main.py new "A sleek CRM dashboard"
```

### 🏁 Choice 3: Plan A (Fast-Path)
Best for one-off components or simple landing pages.

```bash
# Skips all previews and gates; generates code immediately
python main.py new "A simple landing page" --skip-preview
```

---

## 🛠️ Maintenance & Resume Commands

Because Plan C is **stateful**, you can manage your build like a professional project.

```bash
# 📊 View project status (Progress %, Frozen files, Active epic)
python main.py status output/my-project

# 🌀 Resume a build after a pause or crash
python main.py resume output/my-project

# 🎯 Targeted Rebuild: Re-generate or fix a specific Epic
python main.py build-epic output/my-project EPIC_02
```

---

## 🛡️ Core Architecture: The "Safe Path"
- **Spec Forge**: Decomposes monolithic requests into independent Vertical Slices (Epics).
- **Privacy Bridge**: Physically blocks the AI from editing `FROZEN` files without user consent.
- **Impact Mapper**: Predicts the "Blast Radius" of a change before code is generated.
- **Import Fixer (The Healer)**: Automatically resolves broken relative paths between modules during final integration.
- **Telemetry**: Real-time tracking of **TTFV** (Time to First Visual) and **CDR** (Context Density Ratio).

---

## 📚 Project Documentation

| Document | Purpose |
| :--- | :--- |
| `EVALS.md` | Strategic metrics (Trust, EDL, CDR) justifying Plan C. |
| `ImplementationGuide_PlanB.md` | Detailed engineering log of all architectural shifts. |
| `notes.md` | Interview STAR scenarios and engineering core learnings. |
| `TASK.md` | Real-time task tracker and roadmap progress. |

---

**Built with ❤️ for High-Stakes Prototyping.**
