# Antigravity: Multi-Persona Evaluation Framework & Metrics (v2.0)

**Document Purpose:** To define the key performance indicators (KPIs) and stakeholder evaluation factors that drive the strategic evolution of the Antigravity orchestration engine. This framework justifies the architectural shifts from **Plan A** (One-Shot) to **Plan B** (Preview-First) and **Plan C** (Stateful Modular Synthesis).

---

## 1. 👥 Stakeholder Evaluation Matrix

| Persona | Primary Metric | Plan A (One-Shot) | Plan B (Preview) | Plan C (Modular) |
| :--- | :--- | :--- | :--- | :--- |
| **End User** | **Trust & Confidence (PCS)** | **Low:** "Black box" waiting. | **Medium:** Fast visual validation. | **High:** Partnered "Live" build. |
| **Product Manager** | **Error Discovery Latency (EDL)** | **Low:** Discovery post-build. | **Medium:** Catch layout errors. | **High:** Real-time logic validation. |
| **AI Developer** | **System Stability (SHR)** | **Low:** Hallucinations >15k. | **Medium:** Locked Blueprint. | **High:** Frozen File safety. |
| **Financial/Ops** | **Token Efficiency (RTW)** | **Poor:** 100% Rework cost. | **Great:** Spec-only iterations. | **Optimum:** Zero wasted code. |

---

## 2. 📈 Quantitative Definition of Success (KPIs)

### A. End User: Perceived Confidence Score (PCS)
*   **Metric: Time to First Visual (TTFV)**
    *   **Baseline (Plan A):** ~120s - 180s (User waits for full environment setup & code gen).
    *   **Target (Plan C):** **~30s - 45s** (User sees a functional "Vertical Slice" or Primary Page).
*   **Goal:** Maximize user retention by proving "Intent Alignment" within the first minute.

### B. Product Manager: Discovery-to-Fix Ratio (DFR)
*   **Metric: Error Discovery Latency (EDL)**
    *   **Plan A:** Errors found after ~5 mins of build. Fix costs 100% of tokens (regen).
    *   **Plan C:** Errors found in < 30s during the "Epic Gate." Fix costs **< 5% of tokens** (individual file edit).
*   **Goal:** Reduce total "Wall-Clock Time" to a valid MVP by 75%.

### C. AI Developer: Semantic Hallucination Rate (SHR)
*   **Metric: Context Density Stability**
    *   **The Wall:** LLM stability crashes when context > 15k tokens across multiple files.
    *   **Plan C Solution:** Cap "Active Context" to a single **Epic** (approx 3k tokens) while keeping other code in a `FROZEN` state.
*   **Goal:** Maintain constant **SHR < 1%** regardless of total repository size.

### D. System Health: Regression Frequency (RF)
*   **Definition:** Frequency of new features breaking previously working code.
*   **Threshold:** Plan C implements a **"Stateful Freeze"** mechanism. 
*   **Success Criteria:** 0 regressions allowed on `FROZEN` files without an explicit "Thaw Request" to the user.

---

## 🔬 Evaluation Methodologies (Plan C)

### 1. The "Phase-Gate" Demo
Every modular epic must pass a **Browser Subagent Audit**.
- **Input**: Epic implementation.
- **Action**: Browser subagent navigates to the page, captures a screenshot.
- **Verification**: User compares screenshot against original **Vision Preview**.

### 2. Golden Set Regression (GSR)
A library of 20 high-quality "Problem Definitions" (Text + Image).
- **Process**: Weekly automated runs.
- **Metrics**: Track **Cost-to-Success** and **Lines-of-Code-to-Use-Case** ratio.

---

## 💡 Strategic Conclusion
The move to **Plan C (Stateful Modular Synthesis)** is the only way to scale AI coding from "Simple Components" to "Enterprise Workflows."

---

## 4. 🧠 System Intelligence & Orchestration Evals

These metrics evaluate the **cognitive reliability** of the Antigravity Orchestrator—confirming the "system" is thinking modularly and statefully.

| Metric | Factor | Evaluation Goal |
| :--- | :--- | :--- |
| **Planning & Spec Density (PSD)** | **Intent Capture** | 1:1 mapping of User Requirements to Modular Epics in Phase 1. |
| **Epic Affinity Score (EAS)** | **Logical Grouping** | Semantic clustering of components (e.g., Dashboard Sidebar + Dashboard Logic). |
| **Stateful Memory Recall (SMR)** | **Cross-Phase Sync** | Maintaining UI/Prop consistency in Epic 3 based on decisions in Epic 1. |
| **Freeze Compliance (IFC)** | **Instruction Following** | Zero unauthorized edits to "Frozen" (`READ_ONLY`) modules. |
| **Transition Efficiency (TE)** | **Modular Linking** | Minimal token overhead to link Epic B to Epic A without regressions. |

### Why these are distinct from "Development Evals":
Unlike standard coding metrics (linting, build success), these **Intelligence Metrics** measure the orchestrator's ability to act as a **Modular Project Manager**. Success here ensures that as the codebase grows, the system doesn't become "confused" or "brittle"—a common failure state for one-shot AI generators.

---

## 5. 🧱 Production Readiness Gates (The "Go/No-Go" Decision)

These are the outcome-based metrics that determine if the generated code is ready for deployment to a production environment.

| Gate | Primary Metric | Production-Ready Threshold |
| :--- | :--- | :--- |
| **Performance** | **Core Web Vitals** | LCP < 2.5s, CLS < 0.1, Lighthouse Score > 90. |
| **Accessibility** | **WCAG 2.1 Pass** | 100% score on automated a11y audits (ARIA, Alt-text, Contrast). |
| **Security** | **Vulnerability Scan** | Zero High/Medium CVEs in the dependency tree (npm audit). |
| **Observability** | **Telemetry Coverage** | 100% instrumentation of critical user actions (success/error logs). |
| **Test Integrity** | **Minimum Coverage (MCD)** | > 70% Unit Test coverage for core logic; 100% Critical Path Integration tests. |
| **Legal/Risk** | **License Audit Pass** | Zero "Copyleft" or unapproved licenses (e.g., GPL) in dependencies. |
| **Responsiveness** | **Multi-Viewport Pass** | Zero layout regressions on Mobile (375px) vs Desktop (1440px). |
| **SEO & Meta** | **Discovery Pass** | 100% presence of Title, OG-tags, and Description per route. |
| **Efficiency** | **Initial Bundle Size** | Initial JS payload < 200kb (verified via build analyzer). |

### The "Deploy Guard":
In the **Plan C Workflow**, the system automatically runs these gates after the final "Tie & Polish" phase. If any gate fails, the system issues a **"Production Alert"**—a detailed report suggesting automated optimization epics (e.g., "Add Telemetry", "License Fix") before final deployment.

---

## 6. 🛡️ Phase 4: Autonomous Supervisor Metrics (Evals v3.0)

These metrics define the success of the **Self-Healing Loop**. We measure not just code output, but operational resilience.

| Metric | Definition | Target | Why it matters |
| :--- | :--- | :--- | :--- |
| **SRR (Self-Recovery Rate)** | When a build error occurs, how often does the system fix it *without* human help? | **> 90%** | If this is low, the "Autonomous" promise is broken. |
| **MTTR (Mean Time To Recovery)** | How many seconds does it take from "Error Detected" to "Patch Applied"? | **< 15s** | If this is slow, the user will context-switch and lose focus. |
| **Fidelity Score** | Computer Vision similarity score (0-100%) between the *User's Spec* and the *Rendered Screenshot*. | **> 85%** | Ensures the AI isn't just writing "clean code" that looks wrong. |
| **Hallucination Frequency** | Number of times the AI invents a file or import that doesn't exist. | **< 2%** | Measures the effectiveness of our "Context Management" and "Surgical Patching." |

### Decision Framework:
*   If **SRR < 80%** → Prioritize `DevServerMonitor` (Sentinel) improvements.
*   If **Fidelity Score < 80%** → Prioritize `VisualAuditAgent` prompts.

---
---

# ⚠️ [DEPRECATED] Antigravity AI Evaluation Framework (v1.0)
*This section is preserved for historical reference only. Metrics have been superseded by the Multi-Persona Framework above.*

## 1. Executive Summary (Legacy)
Success for Antigravity Prototype Builder is defined by its ability to reliably convert natural language and screenshots into working, high-quality React prototypes that require minimal manual intervention. The system must be fast enough to feel "magic" (<10 mins) and accurate enough to be useful (valid code, >80% visual match).

## 2. Product Health Metrics (Legacy PM View)

| Metric | Definition | Success Threshold |
|--------|------------|-------------------|
| **"First Run" Success Rate** | Percentage of generated projects that run `npm run dev` without manual fixes. | >90% |
| **Visual Fidelity Score** | Structural and stylistic similarity to the input image. | >80% match |
| **Time-to-Interactive (TTI)** | Total wall-clock time from user input to receiving the CLI "Project Ready" message. | <10 minutes |
| **User Intervention Ratio** | Average number of manual file edits required to get the prototype to MVP. | <3 files |
| **Cost Per Prototype** | Total LLM API cost incurred to generate a single valid prototype. | <$2.00 |

## 3. System Health Metrics (Legacy Eng View)

| Metric | Definition | Target |
|--------|------------|--------|
| **Agent Handshake Reliability** | Rate of successful structured data parsing between agents. | >99% |
| **Self-Healing Rate** | % of Validation Agent failures resolved by retries. | >50% |
| **Token Efficiency Ratio** | Ratio of useful code tokens generated vs overhead tokens. | >1:10 |
| **Latency p95** | 95th percentile execution time for the longest agent step. | <45s |
| **Hallucination Rate** | Frequency of generating non-existent imports. | <1% |
| **Context Window Usage** | Average % of context window filled per agent step. | <70% |

---

**END OF DOCUMENT**
