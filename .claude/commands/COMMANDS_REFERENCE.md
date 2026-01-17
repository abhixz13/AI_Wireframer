# PM Thought Partner - Command Reference

Quick reference guide for all available commands in the PM Thought Partner plugin.

---

## 🚀 Workflow Orchestrators

### `/context`
**Set the active Product Area and Feature context for the session**

```bash
/context [Product Area] [Product Feature]
```

**What it does**: Sets a "session scope" so you don't have to repeat the project name in every command. All subsequent commands (journal, wireframe, etc.) will default to this context.

**Examples**:
```bash
/context "Virtual Appliance" "Unified Edge Device Claiming"
/context clear
```

---

### `/portfolio`
**Manage the Product Portfolio (CRUD operations)**

```bash
/portfolio add-area "Name" "Owner"
/portfolio add-initiative "Area" "Name" "Status"
/portfolio list
```

**What it does**: Provides explicit control to Add, List, Update, and Remove Areas, Initiatives, and Explorations in your project state.

---

### `/journal`
**Manually update the project journal (decisions, tasks, status)**

```bash
/journal [update context]
```

**What it does**: Logs decisions, open loops, and status updates to `project-state.md` using natural language. It intelligently categorizes your input.

**Examples**:
```bash
/journal "Decided to use JSON for tokens"
/journal "Unified Edge team needs help with roadmap"
```

---

### `/feature-sprint`
**End-to-end feature development workflow with configurable templates**

```bash
/feature-sprint [Feature Name] [Context/File] --template <template_name>
```

**What it does**: Orchestrates multiple PM skills into a cohesive workflow. Chains together design docs, research, PRD writing, ticket creation, and wireframes with human-in-the-loop checkpoints.

**Templates**:
- `--template implementation`: Read design doc → Retrieve context → Draft PRD → Draft JIRA tickets
- `--template bugfix`: Optimized for bug fixes and patches
- `--template strategy`: Full strategic analysis workflow
- Default: Custom strategy → competitive → PRD flow

**Examples**:
```bash
/feature-sprint "Virtual Appliance Claiming" "simulation-data/Design.txt" --template implementation
/feature-sprint "Login Bug Fix" "JIRA-404" --template bugfix
/feature-sprint "AI Copilot" "Enterprise"
```

**Output**: PRD, JIRA tickets, and optionally wireframes (depending on template)

---

## 📋 Product Documentation

### `/prd`
**Write a Product Requirements Document using modern PRD framework**

```bash
/prd [Feature Name] [Context]
```

**What it does**: Creates comprehensive, decision-focused PRDs following Aakash Gupta's 8/10 quality rule. Includes opportunity framing, success metrics, acceptance criteria, rollout plans, and risk management.

**Framework**: Based on best practices from Aakash Gupta (Product Growth), Marty Cagan (SVPG), and OpenAI.

**Examples**:
```bash
/prd "Dark Mode" "Add toggle to settings, support system preference"
/prd "Email Summarizer" "AI-powered, 10k users, mobile first"
```

**Output**: Markdown PRD file with 10+ sections, measurable metrics, and actionable specifications

---

### `/draft`
**Generate copy-paste ready artifacts (Tickets, PRDs, memos)**

```bash
/draft [artifact type] [context]
```

**What it does**: Creates polished, production-ready documents in standard formats. Optimized for quick copy-paste into JIRA, Notion, or Slack.

**Artifact types**: JIRA tickets, PRDs, strategy memos, meeting notes, status updates

**Examples**:
```bash
/draft "JIRA ticket for user authentication bug"
/draft "PRD for mobile app redesign"
```

**Output**: Formatted document ready for immediate use

---

## 🎨 Design & Prototyping

### `/wireframe`
**Generate interactive HTML/CSS wireframes from PRDs or specs**

```bash
/wireframe [Feature Name] [PRD File or Context]
```

**What it does**: Creates visual wireframes showing UI flows, states, and user interactions.
**Constraints**:
-   **Feature Context**: The requested [Feature Name] MUST exist in the "Feature Context Map" in `project-state.md`.
-   **Scope Awareness**:
    -   **Epic Scope**: If you request a Feature Name, it generates a **Unified Wireframe** (Admin + User views, full lifecycle).
    -   **Ticket Scope**: If you request a specific Ticket ID, it generates a **Focused Wireframe** for that specific component.

**Examples**:
```bash
# Epic Scope (Unified Wireframe)
/wireframe "Virtual Appliance Claiming"

# Ticket Scope (Focused Wireframe)
/wireframe "VA-CLAIM-200"
```

**Output**: Interactive HTML file saved to `simulation-data/Mock_data/`.

---

## 🔍 Research & Analysis

### `/jira`
**Manage local mirrors of JIRA tickets**

```bash
/jira [Ticket-ID]
```

**What it does**: Checks for a local markdown copy of a JIRA ticket. If missing, creates a template for you to fill. If present, loads it as context.

**Examples**:
```bash
/jira ISAOP-11
```

---

### `/competitive-research`
**Research competitor features and market positioning**

```bash
/competitive-research [Topic] [Context/Competitors]
```

**What it does**: Analyzes competitor approaches, feature comparisons, and market gaps. Uses web search to gather current competitive intelligence.

**Examples**:
```bash
/competitive-research "AI Code Assistants" "Pricing models and enterprise features"
/competitive-research "Project Management" "Collaboration features in Asana vs Monday"
```

**Output**: Competitive analysis report with feature matrix and strategic insights

---

### `/index`
**Build and search local documentation index**

```bash
# Index documentation
/index docs <url>
/index file <path>
/index folder <path>

# Search indexed content
/index search <query>

# Manage index
/index list
/index remove <id>
```

**What it does**: Creates semantic search index from documentation websites and files (PDF, Word). Enables fast context retrieval for PRDs and research.

**Examples**:
```bash
/index docs https://docs.intersight.com
/index file ~/Documents/product-spec.pdf
/index search "authentication flow architecture"
/index list
```

**Output**: Indexed knowledge base + search results with relevant snippets

---

## 🧠 Strategic Frameworks

### `/strategy-session`
**Your product soundboard - strategic thinking partner**

```bash
/strategy-session [Topic] [Context/Decision]
```

**What it does**: Applies PM frameworks (Jobs-to-be-Done, Clayton Christensen's theory) to challenge assumptions and sharpen product strategy. Acts as a sparring partner, not a yes-person.

**Examples**:
```bash
/strategy-session "AI Feature Strategy" "Should we build vs buy?"
/strategy-session "Growth vs Retention" "Struggling to prioritize Q3 roadmap"
```

**Output**: Probing questions, framework application, strategic recommendations

---

### `/four-fits`
**Find which fit is broken before scaling**

```bash
/four-fits [Product] [Context]
```

**What it does**: Analyzes Market-Product Fit, Product-Channel Fit, Channel-Model Fit, and Model-Market Fit. Identifies which fit needs work before scaling spend.

**Framework**: Brian Balfour's Four Fits model

**Examples**:
```bash
/four-fits "B2B SaaS Platform" "Targeting SMBs, PLG motion"
/four-fits "Freemium Mobile App" "100K users, ad-supported"
```

**Output**: Fit assessment with specific recommendations for each dimension

---

### `/growth-loops`
**Find your growth loop or stay stuck in linear acquisition**

```bash
/growth-loops [Product] [Context]
```

**What it does**: Identifies sustainable growth loops (viral, content, paid) vs. linear acquisition. Maps user actions that create compounding growth.

**Framework**: Reforge growth loops framework

**Examples**:
```bash
/growth-loops "Developer Tools" "Open source, community driven"
/growth-loops "B2C Marketplace" "Connecting buyers and sellers"
```

**Output**: Growth loop diagram and activation strategy

---

### `/now-next-later`
**Generate a Now-Next-Later roadmap**

```bash
/now-next-later [Product] [Context]
```

**What it does**: Creates flexible roadmap without rigid timelines. Prioritizes initiatives into Now (shipping this quarter), Next (exploring), Later (on radar).

**Framework**: Janna Bastow's roadmap approach

**Examples**:
```bash
/now-next-later "Enterprise SaaS" "50 customers, scaling phase"
/now-next-later "Mobile App" "Scaling from 10K to 100K users"
```

**Output**: Three-tier roadmap with rationale for each bucket

---

### `/pmf-survey`
**Create and analyze PMF survey using Superhuman framework**

```bash
/pmf-survey [Product] [Context]
```

**What it does**: Generates Product-Market Fit survey questions and analysis framework. Uses Rahul Vohra's "very disappointed" threshold methodology.

**Framework**: Superhuman PMF framework (40% "very disappointed" = strong PMF)

**Examples**:
```bash
/pmf-survey "Project Management Tool" "SaaS for creative agencies"
/pmf-survey "AI Writing Assistant" "Chrome extension for email"
```

**Output**: Survey questions, analysis rubric, and interpretation guide

---

### `/four-risks`
**Run Marty Cagan's Four Risks assessment**

```bash
/four-risks [Feature] [Context]
```

**What it does**: Evaluates Value Risk (will customers use it?), Usability Risk (can they figure it out?), Feasibility Risk (can we build it?), and Business Viability Risk (does it work for our business?).

**Framework**: Marty Cagan (SVPG) risk assessment

**Examples**:
```bash
/four-risks "AI Code Completion" "Technical complexity vs user value"
/four-risks "Premium Tier" "$99/month price point"
```

**Output**: Risk assessment matrix with validation experiments for each risk

---

## 📊 Workspace Health

### `/linear-calibrate`
**Analyze Linear workspace health with explicit thresholds**

```bash
/linear-calibrate
```

**What it does**: Audits Linear workspace for hygiene issues: stale issues, unassigned work, scope creep, sprint health. Provides data-driven recommendations.

**Checks**:
- Stale issues (>90 days no update)
- Unassigned work
- Overloaded sprints
- Scope creep patterns

**Examples**:
```bash
/linear-calibrate
```

**Output**: Health metrics, issue counts, and actionable cleanup recommendations

---

### `/issue-audit`
**Understand how a team organizes work in Linear**

```bash
/issue-audit [team name]
```

**What it does**: Deep-dive analysis of a specific Linear team's workflow, labeling conventions, and project organization.

**Examples**:
```bash
/issue-audit "Engineering"
/issue-audit "Product"
```

**Output**: Team workflow analysis and organizational insights

---

### `/project-health`
**Deep-dive health check on a single Linear project**

```bash
/project-health [project-name]
```

**What it does**: Analyzes velocity, blocker patterns, sprint completion rates, and team health signals for a specific project.

**Examples**:
```bash
/project-health "Q1 Platform Redesign"
/project-health "Mobile App 2.0"
```

**Output**: Project health dashboard with trends and risk flags

---

## 🤖 AI Product Features

### `/ai-cost-check`
**Calculate AI feature costs and challenge if you need it**

```bash
/ai-cost-check [Feature Name] [Usage Assumptions]
```

**What it does**: Estimates LLM API costs, latency, and unit economics. Challenges whether AI is the right solution vs. heuristics/rules.

**Examples**:
```bash
/ai-cost-check "Email Categorization" "10K users/day, GPT-4o"
/ai-cost-check "Code Suggestions" "Real-time, low latency required"
```

**Output**: Cost model, break-even analysis, and build/buy/skip recommendation

---

### `/ai-health-check`
**Pre-launch health check for AI features**

```bash
/ai-health-check [Feature Name] [Risk Profile]
```

**What it does**: Validates AI feature readiness: eval coverage, fallback mechanisms, cost guardrails, PII handling, and kill switch plans.

**Checks**:
- Golden set evaluation (≥20 test cases)
- Error rate thresholds
- Fallback to non-AI flow
- Cost per interaction
- Safety and compliance

**Examples**:
```bash
/ai-health-check "Support Chatbot" "Public facing, handles PII"
/ai-health-check "Content Moderation" "High volume, brand safety critical"
```

**Output**: Go/No-Go checklist with blockers highlighted

---

### `/start-evals`
**Start AI evals without overengineering**

```bash
/start-evals [Feature Name] [Success Criteria]
```

**What it does**: Creates starter eval spreadsheet with 20 test cases. Follows Hamel Husain's "start small, scale smart" approach.

**Framework**: PM-friendly evals (not engineering-heavy automation)

**Examples**:
```bash
/start-evals "Subject Line Generator" "Must be <50 chars, engaging tone"
/start-evals "Code Review Bot" "Must catch 90% of syntax errors"
```

**Output**: Spreadsheet template with good/bad/edge case examples

---

### `/prompt-engineering`
**Optimize prompts for production AI features**

```bash
/prompt-engineering [Task Description] [Current Prompt/Constraints]
```

**What it does**: Applies 6-step framework: hard constraints, structure, self-improvement, edge cases, evals, hill climbing.

**Examples**:
```bash
/prompt-engineering "Meeting Summarizer" "Current prompt is too verbose"
/prompt-engineering "Email Shortener" "Must be under 2 sentences"
```

**Output**: Optimized prompt with constraints, examples, and eval plan

---

## 📝 Prioritization & Execution

### `/lno-prioritize`
**Find out if you're spending time on the wrong things**

```bash
/lno-prioritize [current work context]
```

**What it does**: Applies Leverage-Neutral-Overhead framework to identify high-leverage work vs. time sinks.

**Framework**:
- **Leverage**: Work that compounds (automation, frameworks, platforms)
- **Neutral**: Keeps lights on (bug fixes, maintenance)
- **Overhead**: Low-value distractions (meetings, reports)

**Examples**:
```bash
/lno-prioritize "Weekly sprint planning, bug triage, writing docs, building CI pipeline"
/lno-prioritize "Current Q1 initiatives"
```

**Output**: Work categorization with rebalancing recommendations

---

### `/act`
**Autonomous Dispatcher to clear Open Loops**

```bash
/act [Task] [Context]
```

**What it does**: Executes tactical PM work autonomously: draft tickets, update roadmaps, send status updates, research questions.

**Examples**:
```bash
/act "Draft JIRA Tickets" "For authentication refactor"
/act "Update Roadmap" "Based on Q2 strategy session"
```

**Output**: Completed task artifacts (tickets, docs, updates)

---

## 💡 Team Memory & Knowledge

### `/memory-init`
**Initialize team product memory system**

```bash
/memory-init
```

**What it does**: Sets up Phase 1-3 memory capture system: personal notes → team sharing → automatic surfacing.

**Phases**:
1. Personal memory (local notes)
2. Team sharing (Slack/docs)
3. Automatic surfacing (search integration)

**Examples**:
```bash
/memory-init
```

**Output**: Memory system structure and integration guides

---

### `/reflect`
**Pattern recognition across your decisions**

```bash
/reflect [Topic] [Context/Time Period]
```

**What it does**: Analyzes past product decisions to identify patterns, biases, and learning opportunities.

**Examples**:
```bash
/reflect "Feature Prioritization" "Last Quarter"
/reflect "Failed Experiments" "2025 Retrospective"
```

**Output**: Decision patterns, success/failure analysis, and future guidance

---

## 🧪 Specialized Workflows

### `/coder`
**Apply CODER framework to drive AI adoption**

```bash
/coder [Organization] [Context]
```

**What it does**: Analyzes Culture, Ownership, Data, Experimentation, Readiness for AI transformation.

**Framework**: Brian Balfour's CODER organizational change model

**Examples**:
```bash
/coder "Enterprise Org" "500 engineers, waterfall"
/coder "Startup" "Transitioning to AI-first"
```

**Output**: Readiness assessment and adoption roadmap

---

## 🛡️ Content Refinement & Safety

### `/refine`
**Transform scratchpad outputs into professional formats**

```bash
/refine [File] [Style]
```

**What it does**: Polishes verbose or conversational outputs into specific professional styles (Executive, Engineering, Public). Removes educational fluff.

**Interactive Mode**: If you run `/refine` without arguments, the command will prompt you for:
1. Which file to refine
2. Which style to apply

**Styles**:
- `executive`: Concise, decision-focused
- `engineering`: Technical, implementation-focused
- `public`: Blog-post style, engaging
- `memo`: Amazon-style 6-pager format

**Examples**:
```bash
# With arguments
/refine "simulation-data/Growth-Loops.md" executive
/refine "simulation-data/PRD.md" public

# Interactive mode (no arguments)
/refine
# → "Which file would you like to refine?"
# → "Which style should I use? (executive, engineering, public, or memo)"
```

**Output**: Refined document saved as `[filename]_[style].md`

---

### `/anonymize`
**Redact sensitive information for safe sharing**

```bash
/anonymize [File]
```

**What it does**: Scans for and redacts PII (names, emails, phones) and sensitive financial data.

**Interactive Mode**: If you run `/anonymize` without arguments, the command will prompt you for:
- Which file to anonymize

**Examples**:
```bash
# With argument
/anonymize "simulation-data/Strategy-Memo.md"

# Interactive mode (no argument)
/anonymize
# → "Which file would you like to anonymize? (Provide the file path)"
```

**Output**: Redacted document saved as `[filename]_anonymized.md`

**Privacy Safe**: Runs locally via Python script - file contents are NOT sent to LLM

---

## 📚 Quick Start Examples

**Full Feature Development**:
```bash
/feature-sprint "Payment Processing v2" "design-docs/payments.txt" --template implementation
# → PRD + JIRA tickets + wireframes
```

**Strategic Decision**:
```bash
/strategy-session "Should we pivot to AI-first positioning?"
/four-risks "AI code assistant at $20/month"
/ai-cost-check "Real-time AI suggestions"
# → Strategic analysis + risk assessment + cost model
```

**Workspace Hygiene**:
```bash
/linear-calibrate
/project-health "Q1 Infrastructure"
/issue-audit "Engineering"
# → Health metrics + cleanup tasks
```

**Quick Artifact Creation**:
```bash
/draft "JIRA ticket for login bug on mobile"
/wireframe "User onboarding flow with 3 steps"
# → Ready-to-use tickets and wireframes
```

---

## 🎯 Command Selection Guide

**Use `/feature-sprint`** when:
- You have design docs and want end-to-end artifacts (PRD → tickets → wireframes)
- You need a repeatable workflow with HITL checkpoints
- You're executing a known playbook (implementation, bugfix, strategy)

**Use `/strategy-session`** when:
- You're facing a strategic decision and need a thinking partner
- Your assumptions need challenging
- You want framework-based analysis (JTBD, Four Fits, Growth Loops)

**Use `/draft`** when:
- You need a quick, polished artifact for a single task
- No complex workflow needed, just one deliverable

**Use `/prd`** when:
- You need a standalone PRD without the full sprint workflow
- You're iterating on an existing spec

**Use `/wireframe`** when:
- You have a PRD and need visual validation
- Design feedback is needed before engineering starts

**Use `/index`** when:
- You want to build organizational knowledge for faster context retrieval
- You have docs/PDFs that get referenced frequently in PRDs

---

## Configuration Files

**Feature Sprint Templates**:
- `.claude/feature-sprint-config.yml` (Default)
- `.claude/feature-sprint-implementation.yml` (Design doc → PRD → Tickets)
- `.claude/feature-sprint-bugfix.yml` (Bug-focused workflow)
- `.claude/feature-sprint-strategy.yml` (Strategy → Competitive → PRD)

**Customization**: Edit YAML files to add/remove steps, change HITL checkpoints, or create new templates.

---

## Output Locations

**PRDs**: `simulation-data/PRD-*.md`
**JIRA Tickets**: `simulation-data/JIRA-Tickets-*.md`
**Wireframes**: `simulation-data/Mock_data/*.html`
**Indexed Docs**: `simulation-data/knowledge/indexed-docs/`
**Session Notes**: `sessions/` (gitignored)

---

**For detailed framework documentation**: See `frameworks/` directory
**For thought leader profiles**: See `thought-leaders/` directory
**For attribution**: See `sources.yml`
