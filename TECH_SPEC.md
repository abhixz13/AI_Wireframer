# Antigravity Prototype Builder - Technical Specification
**Version:** 1.0
**Phase:** 1 (MVP)
**Last Updated:** 2026-01-12

---

## 1. Executive Summary

The Antigravity Prototype Builder is an AI-powered agent-based system that converts text descriptions and screenshots into working React prototypes. Built on a multi-agent architecture with specialized AI agents, it leverages multi-modal LLMs (GPT-4, Gemini) to generate high-quality wireframes and code for complex prototypes.

### Key Differentiators
- **Agent-based intelligence**: Specialized agents coordinate to handle planning, design, and code generation
- **Multi-step visual analysis**: Advanced screenshot-to-code using iterative refinement
- **ReactFlow integration**: Built-in support for drag-and-drop node-based UIs
- **Local-first**: Complete ownership and control of generated code

---

## 2. System Architecture

### 2.1 Agent-Based System Design

```
┌─────────────────────────────────────────────────────────────┐
│                     Orchestrator Agent                       │
│            (Coordinates all specialized agents)              │
└───────────────┬─────────────────────────────────────────────┘
                │
    ┌───────────┼───────────┬──────────────┬─────────────┐
    │           │           │              │             │
    ▼           ▼           ▼              ▼             ▼
┌────────┐ ┌────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│Planning│ │ Vision │ │Component │ │   Code   │ │Validation│
│ Agent  │ │ Agent  │ │  Design  │ │Generator │ │  Agent   │
│        │ │        │ │  Agent   │ │  Agent   │ │          │
└────────┘ └────────┘ └──────────┘ └──────────┘ └──────────┘
```

### 2.2 Agent Specifications

#### **Orchestrator Agent**
- **Role**: Coordinates workflow, routes tasks, manages agent communication
- **Responsibilities**:
  - Parse user input (text/screenshot)
  - Determine execution plan
  - Delegate to specialized agents
  - Aggregate results
  - Handle error recovery
- **Tech**: Python, PydanticAI for type-safe agent orchestration

#### **Planning Agent**
- **Role**: Analyzes requirements and creates implementation plan
- **Responsibilities**:
  - Parse natural language descriptions
  - Extract features, pages, and navigation structure
  - Define component hierarchy
  - Create routing schema
- **LLM**: GPT-4o (reasoning optimized)
- **Output**: Structured JSON plan with pages, components, dependencies

#### **Vision Agent**
- **Role**: Analyzes screenshots using multi-step approach
- **Responsibilities**:
  - **Step 1**: Layout extraction (grid, hierarchy, spacing)
  - **Step 2**: Component identification (buttons, forms, cards, etc.)
  - **Step 3**: Visual refinement (colors, typography, styling)
- **LLMs**: GPT-4o + Gemini 2.0 Flash (ensemble approach)
- **Output**: Detailed wireframe specification with visual attributes

#### **Component Design Agent**
- **Role**: Translates wireframes into React component architecture
- **Responsibilities**:
  - Map wireframe elements to React components
  - Design component props/state
  - Define data flow patterns
  - Handle ReactFlow nodes/edges for drag-and-drop UIs
- **LLM**: GPT-4o (code generation optimized)
- **Output**: Component specifications with props, types, styling

#### **Code Generator Agent**
- **Role**: Generates production-ready React/TypeScript code
- **Responsibilities**:
  - Create Vite project structure
  - Generate React components
  - Implement routing (React Router)
  - Add ReactFlow for drag-and-drop features
  - Apply Tailwind CSS styling
  - Include TypeScript types
- **LLM**: GPT-4o (best code quality)
- **Output**: Complete Vite + React project with files

#### **Validation Agent**
- **Role**: Ensures code quality and correctness
- **Responsibilities**:
  - Syntax validation
  - Type checking
  - Component render testing
  - Build verification
  - Visual regression checks (against original screenshot)
- **Tools**: ESLint, TypeScript compiler, Playwright
- **Output**: Validation report with pass/fail status

#### **Modification Agent** (Phase 1 - Cost Optimization)
- **Role**: Applies delta changes to existing projects
- **Responsibilities**:
  - Parse existing React/TypeScript project structure
  - Identify minimal files to modify based on natural language request
  - Apply surgical edits (change only affected code)
  - Preserve user's manual edits outside modification scope
  - Validate TypeScript compilation after changes
- **LLM**: GPT-4o (high-quality code edits)
- **Output**: ModificationResult with list of changed files and token usage
- **Cost Benefit**: 66-90% token reduction vs full regeneration

---

## 3. Technology Stack

### 3.1 Core Framework
- **Frontend**: Vite + React 18 + TypeScript
- **Routing**: React Router v6
- **Drag & Drop**: ReactFlow (for node-based UIs)
- **Styling**: Tailwind CSS
- **State Management**: React Context + Hooks (Zustand for complex state)

### 3.2 Agent Infrastructure
- **Agent Framework**: PydanticAI (type-safe, lightweight orchestration)
- **LLM Providers**:
  - GPT-4o (OpenAI API) via PydanticAI
  - Gemini 2.0 Flash (Google AI API) via PydanticAI
- **Communication**: Sequential agent execution with typed results
- **Storage**: Local file system (generated code), SQLite (metadata)

### 3.3 Development Tools
- **Testing**: Pytest (agent logic), Vitest (React components)
- **Code Quality**: Black, Ruff, ESLint, Prettier
- **Type Checking**: mypy (Python), TypeScript compiler
- **Build**: Vite bundler

---

## 4. Data Flow

### 4.1 Text-to-Prototype Flow

```
User Input (Text Description)
    ↓
Orchestrator Agent
    ↓
Planning Agent → Creates structured plan
    ↓
Component Design Agent → Designs architecture
    ↓
Code Generator Agent → Generates React code
    ↓
Validation Agent → Validates & tests
    ↓
Output: Working Vite + React project
```

### 4.2 Screenshot-to-Prototype Flow (Multi-Step)

```
User Input (Screenshot/Image)
    ↓
Orchestrator Agent
    ↓
Vision Agent (Step 1: Layout Extraction)
    ↓ (Grid, hierarchy, spacing data)
Vision Agent (Step 2: Component Identification)
    ↓ (UI components, interactions)
Vision Agent (Step 3: Visual Refinement)
    ↓ (Colors, fonts, final styling)
Component Design Agent
    ↓
Code Generator Agent
    ↓
Validation Agent (Visual regression test)
    ↓
Output: React prototype matching screenshot (>80% accuracy)
```

---

## 5. Core Features (Phase 1 MVP)

### 5.1 Text-to-Prototype
**Timeline**: <5 minutes for simple apps, <10 minutes for complex multi-page apps

**Capabilities**:
- Parse natural language feature descriptions
- Generate multi-page React applications
- Auto-configure routing between pages
- Create responsive layouts with Tailwind CSS
- Support common UI patterns (forms, tables, cards, modals)

**Example Input**:
```
"Build a task management app with three pages:
1. Dashboard with task cards
2. Task detail page with comments
3. Settings page with user profile"
```

**Example Output**:
- Vite project with 3 routed pages
- Reusable components (TaskCard, CommentList, ProfileForm)
- Tailwind-styled responsive UI
- TypeScript types for all data

### 5.2 Screenshot-to-Code
**Timeline**: <10 minutes including multi-step analysis
**Accuracy Target**: >80% visual similarity

**Capabilities**:
- Accept PNG/JPG uploads
- Multi-step analysis using GPT-4o + Gemini ensemble
- Extract layout structure (grid, flexbox, positioning)
- Identify UI components (buttons, inputs, navigation)
- Replicate visual styling (colors, fonts, spacing)
- Generate matching React components

**Multi-Step Process**:
1. **Layout Pass**: Identify page structure, grid system, spacing
2. **Component Pass**: Recognize UI elements, interactions, states
3. **Styling Pass**: Extract colors, typography, shadows, borders
4. **Synthesis**: Combine insights into cohesive React code

**Visual Regression Testing**:
- Use Playwright to render generated code
- Compare screenshot to original using pixel-diff
- Report similarity percentage
- Iterate if <80% match

### 5.3 ReactFlow Integration
**Purpose**: Enable drag-and-drop node-based UIs (flowcharts, diagrams, workflows)

**Capabilities**:
- Auto-detect when user describes node-based interfaces
- Generate ReactFlow boilerplate (nodes, edges, controls)
- Create custom node types
- Implement drag-and-drop interactions
- Style nodes with Tailwind CSS

**Example Use Cases**:
- Workflow builders
- Flowchart editors
- Mind mapping tools
- System architecture diagrams

---

## 6. File Structure

```
antigravity-builder/
├── agents/                      # AI agent implementations
│   ├── __init__.py
│   ├── orchestrator/
│   │   ├── agent.py            # Orchestrator logic
│   │   ├── prompts.py          # System prompts
│   │   └── tools.py            # Utility functions
│   ├── planning/
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   └── tools.py
│   ├── vision/
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   ├── tools.py
│   │   └── ensemble.py         # Multi-model coordination
│   ├── component_design/
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   └── tools.py
│   ├── code_generator/
│   │   ├── agent.py
│   │   ├── prompts.py
│   │   ├── tools.py
│   │   └── templates/          # Vite/React templates
│   └── validation/
│       ├── agent.py
│       ├── prompts.py
│       └── tools.py
├── core/
│   ├── __init__.py
│   ├── config.py               # Configuration management
│   ├── llm_client.py           # LLM API wrapper
│   └── message_bus.py          # Agent communication
├── output/                      # Generated projects
├── tests/
│   ├── unit/                   # Unit tests for agents
│   ├── integration/            # End-to-end tests
│   └── fixtures/               # Test data
├── main.py                      # Entry point
├── requirements.txt
├── pyproject.toml
├── PLANNING.md                  # Architecture doc
├── TASK.md                      # Task tracker
└── README.md
```

---

## 7. API Specifications

### 7.1 Orchestrator Agent API

```python
class OrchestratorAgent:
    def process_text_input(
        self,
        description: str,
        options: Dict[str, Any] = None
    ) -> ProjectOutput:
        """
        Convert text description to React prototype.

        Args:
            description: Natural language feature description
            options: Optional config (theme, framework preferences)

        Returns:
            ProjectOutput with file paths and metadata
        """
        pass

    def process_screenshot_input(
        self,
        image_path: str,
        context: str = None
    ) -> ProjectOutput:
        """
        Convert screenshot to React prototype using multi-step analysis.

        Args:
            image_path: Path to uploaded screenshot
            context: Optional text context about the design

        Returns:
            ProjectOutput with file paths and similarity score
        """
        pass
```

### 7.2 Data Models

```python
from pydantic import BaseModel
from typing import List, Dict, Optional

class Page(BaseModel):
    """Represents a single page/route."""
    name: str
    route: str
    components: List[str]
    description: str

class Component(BaseModel):
    """Represents a React component."""
    name: str
    type: str  # 'functional', 'class'
    props: Dict[str, str]
    children: List[str]
    styling: Dict[str, Any]

class ProjectPlan(BaseModel):
    """Output from Planning Agent."""
    pages: List[Page]
    components: List[Component]
    routing_config: Dict[str, str]
    dependencies: List[str]

class WireframeSpec(BaseModel):
    """Output from Vision Agent."""
    layout: Dict[str, Any]  # Grid/flex structure
    elements: List[Dict[str, Any]]  # UI components
    styling: Dict[str, Any]  # Colors, fonts, spacing
    similarity_score: Optional[float]

class ProjectOutput(BaseModel):
    """Final output."""
    project_path: str
    entry_file: str
    pages: List[str]
    components: List[str]
    validation_report: Dict[str, Any]
    metadata: Dict[str, Any]
```

---

## 8. Implementation Phases

### Phase 1: MVP (Current Scope)
**Duration**: 4-6 weeks
**Features**:
- ✅ Text-to-prototype (basic multi-page apps)
- ✅ Screenshot-to-code (multi-step analysis)
- ✅ ReactFlow support
- ✅ Agent orchestration framework
- ✅ Vite + React + TypeScript generation
- ✅ Basic validation (syntax, types, build)

**Excluded from Phase 1**:
- ❌ Visual drag-and-drop editor
- ❌ Code export UI (just file system output)
- ❌ Advanced styling themes
- ❌ Database integration

### Phase 2: Enhancement (Future)
- Interactive visual editor for post-generation tweaks
- Export to ZIP/GitHub
- Theme library (Material, Chakra, shadcn/ui)
- API endpoint generation
- Database schema generation

### Phase 3: Advanced (Future)
- Real-time collaboration
- Version control integration
- Component library management
- A/B testing variants
- Production deployment

---

## 9. Success Criteria

### 9.1 Performance Metrics
| Metric | Target | Measurement |
|--------|--------|-------------|
| Text-to-prototype speed | <10 mins | End-to-end time |
| Screenshot accuracy | >80% | Visual similarity score |
| Code quality | 100% compile rate | TypeScript/ESLint |
| Agent coordination | <3 failures/100 runs | Error rate |

### 9.2 Quality Standards
- **Code Quality**: All generated code must pass TypeScript strict mode
- **Test Coverage**: Agent functions must have >80% unit test coverage
- **Documentation**: Every agent must have comprehensive docstrings
- **Error Handling**: Graceful fallback for LLM failures (retry with alternative model)

### 9.3 User Experience
- **Setup Time**: <5 minutes to install and run first prototype
- **Learning Curve**: Zero React knowledge required to generate prototypes
- **Iteration Speed**: <2 minutes to regenerate with changes

---

## 10. Technical Constraints & Decisions

### 10.1 Design Decisions

**Why Agent-Based Architecture?**
- Complex prototypes require intelligent decision-making at multiple stages
- Specialized agents can leverage different LLM strengths (GPT-4o for code, Gemini for vision)
- Easier to iterate and improve individual agent capabilities
- Natural parallelization opportunities

**Why Multi-Step Screenshot Analysis?**
- Single-shot vision-to-code often misses nuance (spacing, hierarchy)
- Iterative refinement allows correction of errors in early steps
- Ensemble approach (GPT-4o + Gemini) leverages complementary strengths
- Enables visual regression testing with clear success metrics

**Why Vite + React?**
- Fast dev server and build times
- Modern tooling with great TypeScript support
- Smaller bundle sizes than CRA
- Industry momentum and active ecosystem

**Why ReactFlow?**
- Best-in-class library for node-based UIs
- Handles complex drag-and-drop interactions out of the box
- Extensible custom node system
- Aligns with target use cases (diagrams, workflows)

### 10.2 Technical Constraints
- **Local Execution**: Must run entirely on MacBook (no cloud dependencies)
- **API Costs**: Use smaller models (Flash, Haiku) where possible to minimize costs
- **File Size**: No single file >500 lines (enforced by linters)
- **Response Time**: LLM calls must timeout after 60 seconds with fallback
- **Memory**: Keep agent state minimal to support concurrent requests

### 10.3 Risk Mitigation

| Risk | Impact | Mitigation |
|------|--------|------------|
| LLM API failures | High | Retry logic, fallback models, cached responses |
| Poor screenshot accuracy | Medium | Multi-step refinement, ensemble models, human feedback loop |
| Complex routing edge cases | Medium | Extensive test suite, fallback to simple routing |
| ReactFlow learning curve | Low | Template library, documentation, examples |

---

## 11. Development Workflow

### 11.1 Agent Development Process
1. **Define Agent**: Document role, responsibilities, inputs/outputs
2. **Write Prompts**: Create system prompts in `prompts.py`
3. **Implement Tools**: Build helper functions in `tools.py`
4. **Agent Logic**: Implement main agent in `agent.py` (<500 lines)
5. **Unit Tests**: Write Pytest tests for all tools (>80% coverage)
6. **Integration Test**: Test agent within orchestrator workflow
7. **Update Docs**: Update PLANNING.md and docstrings

### 11.2 Testing Strategy
```python
# Example test structure
tests/
├── unit/
│   ├── test_planning_agent_tools.py
│   ├── test_vision_agent_tools.py
│   └── test_code_generator_tools.py
├── integration/
│   ├── test_text_to_prototype_flow.py
│   └── test_screenshot_to_code_flow.py
└── fixtures/
    ├── sample_descriptions.json
    └── sample_screenshots/
```

### 11.3 Git Workflow
- **Main Branch**: Always production-ready
- **Feature Branches**: `feature/agent-name` or `feature/capability`
- **Commit Messages**: Conventional commits (feat:, fix:, docs:, test:)
- **PR Requirements**: All tests pass, code review, documentation updated

---

## 12. Monitoring & Observability

### 12.1 Agent Telemetry
```python
class AgentMetrics:
    execution_time: float
    llm_calls: int
    tokens_used: int
    error_count: int
    success: bool
```

### 12.2 Logging Strategy
- **DEBUG**: Agent decisions, LLM prompts/responses
- **INFO**: Workflow milestones (agent started/completed)
- **WARNING**: Fallback activations, retries
- **ERROR**: Agent failures, validation errors

### 12.3 Performance Tracking
- Log all metrics to SQLite database
- Dashboard showing:
  - Average generation time per input type
  - Success rate by agent
  - LLM token usage and costs
  - Visual similarity scores over time

---

## 13. Future Considerations

### 13.1 Scalability
- Add Redis for caching LLM responses
- Implement agent result caching for similar inputs
- Parallel agent execution where possible
- Queue system for batch processing

### 13.2 Extensibility
- Plugin system for custom agents
- Template marketplace for common patterns
- Custom component library support
- Integration with design tools (Figma API)

### 13.3 Advanced Features
- **Natural Language Editing**: "Make the header blue" updates existing code
- **Diff Generation**: Show changes between iterations
- **A/B Variants**: Generate multiple design options
- **Accessibility**: Auto-generate ARIA labels, keyboard nav

---

## 14. References & Resources

### 14.1 Documentation
- [React Documentation](https://react.dev)
- [Vite Guide](https://vitejs.dev/guide/)
- [ReactFlow Docs](https://reactflow.dev)
- [PydanticAI Documentation](https://ai.pydantic.dev)

### 14.2 LLM APIs
- [OpenAI API](https://platform.openai.com/docs)
- [Google Gemini API](https://ai.google.dev/docs)

### 14.3 Agent Architecture Patterns
- Multi-agent systems design
- Event-driven architecture
- Microservices communication patterns

---

## Appendix A: Example Prompts

### Planning Agent System Prompt
```
You are a React application planning specialist. Given a natural language
description, extract:
1. List of pages/routes
2. Navigation structure
3. Component hierarchy
4. Required features per page

Output structured JSON following the ProjectPlan schema. Focus on clarity
and modularity. Prefer composition over complexity.
```

### Vision Agent System Prompt (Step 1: Layout)
```
You are a UI layout analyzer. Given a screenshot, identify:
1. Overall layout system (grid, flex, absolute positioning)
2. Major sections and their dimensions
3. Spacing patterns (margins, padding, gaps)
4. Responsive breakpoint hints

Output JSON with layout specifications. Ignore colors/fonts for now.
```

---

**End of Technical Specification**
