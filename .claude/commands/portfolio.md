---
description: Manage the Product Portfolio (Areas, Initiatives, Explorations) in project-state.md
argument-hint: [subcommand] [arguments...]
---

# Portfolio Manager

**Purpose:** Provides explicit CRUD (Create, Read, Update, Delete) operations for the `project-state.md` file, allowing you to manage the structure of your product portfolio.

## Usage

```bash
/portfolio [subcommand] [arguments...]
```

## Subcommands

### 1. Create

*   **`add-area [Name] [Owner]`**
    *   Creates a new "Area" section in the Product Portfolio.
    *   Example: `/portfolio add-area "Cloud Networking" "Network PM"`

*   **`add-initiative [Area] [Name] [Status]`**
    *   Adds a new Initiative (Feature) row to an existing Area table.
    *   Example: `/portfolio add-initiative "Virtual Appliance" "Offline Updates" "Planning"`

*   **`add-exploration [Name]`**
    *   Adds a new item to the "Active Explorations" list.
    *   Example: `/portfolio add-exploration "GenAI for Support"`

### 2. Read

*   **`list`**
    *   Displays the full hierarchy of Areas, Initiatives, and Explorations.

### 3. Update

*   **`update-status [Initiative] [New Status]`**
    *   Updates the status cell for a specific Initiative.
    *   Example: `/portfolio update-status "Device Claiming" "🟢 Released"`

### 4. Delete

*   **`remove [Name]`**
    *   Smartly removes an item. It searches for an Initiative or Exploration with that name and deletes the corresponding row or bullet point.
    *   Example: `/portfolio remove "GenAI for Support"`

## Behavior

1.  **Load State**: Reads `simulation-data/project-state/project-state.md`.
2.  **Execute Operation**: Performs the requested modification.
3.  **Save State**: Writes the updated content back to the file.
4.  **Confirm**: Outputs a success message confirming exactly what changed.
