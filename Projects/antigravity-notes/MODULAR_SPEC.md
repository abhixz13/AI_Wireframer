# Modular Specification: antigravity-notes

**Strategy:** Plan C (Modular Synthesis)

## Epic Roadmap
### EPIC_01: Source Management Sidebar (Screen 1)
- **Description:** A sidebar for managing sources including options to add sources, list files with selection checkboxes, and state indicators for uploaded documents.
- **Files:** src/pages/SourceManagementPage.tsx, src/components/organisms/SourceList.tsx, src/components/molecules/ActionButton.tsx, src/components/atoms/Checkbox.tsx
- **Dependencies:** None

### EPIC_02: Navigation Header (Screen 2)
- **Description:** A header for navigation featuring breadcrumbs, user actions like sharing and toggling the notebook guide, and displaying a user profile avatar.
- **Files:** src/components/organisms/Header.tsx, src/components/molecules/Breadcrumb.tsx, src/components/molecules/ActionButton.tsx, src/components/atoms/Avatar.tsx
- **Dependencies:** None

### EPIC_03: Main Chat Area (Screen 3)
- **Description:** The main interaction zone where users can query the AI, see generated responses, and manage their chat history with embedded citation tooltips.
- **Files:** src/pages/MainChatPage.tsx, src/components/organisms/ChatHistory.tsx, src/components/molecules/SuggestionChip.tsx, src/components/molecules/CitationTooltip.tsx, src/components/atoms/InputField.tsx
- **Dependencies:** EPIC_01

### EPIC_04: Notebook Guide Panel (Screen 4)
- **Description:** A dashboard view that displays a summary of selected sources with key topics and an audio overview generation feature.
- **Files:** src/pages/NotebookGuidePage.tsx, src/components/organisms/NotebookSummary.tsx, src/components/organisms/KeyTopics.tsx, src/components/organisms/AudioOverview.tsx, src/components/molecules/ActionButton.tsx
- **Dependencies:** None

