---
description: Orchestrates a custom feature development workflow defined in config.
argument-hint: <feature idea> [context] [--template <name>]
---

# Feature Sprint Orchestrator

This command runs a custom workflow defined in `.claude/feature-sprint-config.yml`. It iterates through the defined steps, executing commands or reading files, with configurable HITL checkpoints.

## Usage

```
/feature-sprint [Feature Idea / Context] [--template <template_name>]
```

**Examples:**
```bash
/feature-sprint "Unified Edge" "Security"
/feature-sprint "Login Bug" --template bugfix
```

## Workflow Logic

1.  **Initialization**:
    -   **Parse Template**: Check for `--template` or `-t` argument.
        -   Default: `.claude/feature-sprint-config.yml`
        -   If `--template bugfix`: Load `.claude/feature-sprint-bugfix.yml`
    -   **Load Config**: Read the selected YAML file.
    -   **Parse Variables**: Check if `variables` are defined in the config.
    -   **Input Mapping**: Map the command-line arguments to these variables in order.
        -   *Example:* `/feature-sprint "Unified Edge" "Security"` -> `{feature_name: "Unified Edge", focus_area: "Security"}`.
    -   If arguments are missing, prompt the user or error out.

2.  **Execution Loop**: Iterate through each step in the `steps` list.

### Step Execution Logic

For each step:

1.  **Variable Substitution**:
    -   Replace any `{variable_name}` placeholders in the `command` string with the mapped values.
    -   *Example:* `/index search '{feature_name}'` -> `/index search 'Unified Edge'`
    -   **NEW:** Replace placeholders in the `files` list as well.
        -   *Example:* `files: ["{design_doc}"]` -> `files: ["simulation-data/Design_docs/VA.txt"]`

2.  **Check Action Type**:
    -   If `action: "read"`: Read the specified `files` (after substitution) and add them to the context.
    -   If `command` is specified: Prepare to run the substituted slash command.

3.  **HITL Check**:
    -   If `hitl: true`: **PAUSE**. Inform the user about the upcoming step (e.g., "Ready to run Competitive Analysis for Unified Edge"). Wait for confirmation.
    -   If `hitl: false`: Proceed immediately.

4.  **Execute**:
    -   Run the command or action.
    -   Capture the output.
    -   **Context Chaining**: Pass the output of this step as context to the next step.

### Completion
-   **Output**: Provide a summary of all steps completed and artifacts created.
