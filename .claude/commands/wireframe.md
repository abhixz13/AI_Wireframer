---
description: Generates wireframes from Features, PRDs, or Screenshots/Notes.
argument-hint: <feature name> OR <image path>
---

# Wireframe Generator

Generates visual wireframes (HTML/CSS/React) for features. Supports two modes:
1.  **Feature-based**: From PRDs/Tickets in the project state.
2.  **Ad-hoc / Multimodal**: From screenshots, images, or scratchpad notes.

## Usage

```bash
# 1. Feature-based (Linked to Project State)
/wireframe [Feature Name] [PRD File or Context]

# 2. Ad-hoc / Multimodal (Direct Generation)
/wireframe [Image Path] [Notes]
```

## Examples

```bash
# Feature Mode
/wireframe "Virtual Appliance Claiming"
/wireframe JIRA-203-saas-appliance.md

# Ad-hoc Mode (Multimodal)
/wireframe dashboard_screenshot.png "Make it dark mode"
/wireframe scratchpad.txt "Focus on location filtering"
```

## Behavior

### Mode 1: Feature-based (Legacy)
1.  **Validate**: Check `project-state.md` for the Feature Name.
2.  **Context**: Retrieve linked PRDs/Tickets.
3.  **Generate**: Create wireframe based on specs.
4.  **Save**: To `simulation-data/Mock_data/[FeatureName]/`.

### Mode 2: Ad-hoc / Multimodal (New)
1.  **Analyze Input**:
    *   **If Image**: Use **Multimodal Vision** to analyze layout, components, and style from the screenshot.
    *   **If Text**: Analyze requirements and constraints.
2.  **Structure**: Internally map the input to the **Wireframe Prompt Template** (Context, Data Model, Layout, Logic).
3.  **Generate**:
    *   Create a **Vite React** project structure.
    *   Generate `App.tsx` and components using Tailwind CSS and Lucide React.
4.  **Save**: To `simulation-data/Mock_data/adhoc_[timestamp]/`.
