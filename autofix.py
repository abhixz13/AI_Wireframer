import sys
from pathlib import Path
import os

# Add the project root to sys.path so we can import the agents
sys.path.append(os.getcwd())

from agents.autonomous.surgeon.patcher import SurgicalPatcher

project_root = Path("Projects/antigravity-notes")
app_tsx = project_root / "src" / "App.tsx"

print(f"🏥 Starting Systemic Repair on {app_tsx}...")

# 1. Fix Identifier Redundancy (Mental Model: Surgeon)
# Remove the duplicate MainLayout import from pages
success_dedupe = SurgicalPatcher.remove_duplicate_import(app_tsx, "MainLayout")
if success_dedupe:
    print("✅ Successfully removed duplicate MainLayout import.")

# 2. Fix Broken Import Path
# Ensure MainLayout points to layouts/
success_relocate = SurgicalPatcher.relocate_import(app_tsx, "./pages/MainLayout", project_root)
if success_relocate:
    print("✅ Successfully relocated MainLayout to layouts/ folder.")

# 3. Fix Infinite Recursion (Mental Model: Orchestrator logic)
# We replace path="/" element={<MainLayout />} with path="/" element={<NotebookListPage />}
search_str = 'path="/" element={<MainLayout />}'
replace_str = 'path="/" element={<NotebookListPage />}'

success_recursion = SurgicalPatcher.apply_diff_patch(app_tsx, search_str, replace_str)
if success_recursion:
    print("✅ Successfully fixed infinite recursion (Paradox) in App.tsx.")

print("🎉 Systemic Repair Complete.")
