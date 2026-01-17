"""Import Fixer - Automated path resolution for modular integration."""
import os
import re
from pathlib import Path
from typing import List, Tuple

class ImportFixer:
    """Scans and repairs broken relative imports in the project."""

    # Matches: import { something } from './somewhere' or import something from '../somewhere'
    IMPORT_PATTERN = re.compile(r"(import\s+.*?from\s+['\"])(.*?)['\"]")

    def __init__(self, project_root: str):
        self.project_root = Path(project_root)
        self.src_root = self.project_root / "src"

    def fix_all_files(self) -> List[str]:
        """Iterate through all ts/tsx files and repair imports."""
        fixed_files = []
        for root, _, files in os.walk(self.src_root):
            for file in files:
                if file.endswith((".ts", ".tsx")):
                    file_path = Path(root) / file
                    if self.fix_file(file_path):
                        fixed_files.append(str(file_path.relative_to(self.project_root)))
        return fixed_files

    def fix_file(self, file_path: Path) -> bool:
        """Repair a single file's imports. Returns True if changes were made."""
        content = file_path.read_text()
        new_content = self.IMPORT_PATTERN.sub(
            lambda m: self._resolve_match(m, file_path), 
            content
        )
        
        if content != new_content:
            file_path.write_text(new_content)
            return True
        return False

    def _resolve_match(self, match: re.Match, current_file: Path) -> str:
        """Helper to resolve a single import path string."""
        prefix = match.group(1)
        original_path = match.group(2)

        # Skip absolute imports (like 'react' or '@core/...')
        if not original_path.startswith("."):
            return match.group(0)

        # 1. Check if the path is already valid
        current_dir = current_file.parent
        # Try as file or as dir/index
        possible_targets = [
            current_dir / f"{original_path}.tsx",
            current_dir / f"{original_path}.ts",
            current_dir / f"{original_path}/index.tsx",
            current_dir / f"{original_path}/index.ts",
            (current_dir / original_path).resolve() # Direct match if it has extension
        ]
        
        if any(p.exists() for p in possible_targets):
            return match.group(0)

        # 2. Path is broken. Try to find the file in the project
        target_basename = os.path.basename(original_path)
        found_path = self._find_file_globally(target_basename)
        
        if found_path:
            # Calculate new relative path
            # relpath returns path from start to target.
            rel_path = os.path.relpath(found_path, current_dir)
            
            # Ensure it starts with ./ or ../
            if not rel_path.startswith("."):
                rel_path = "./" + rel_path
                
            # Remove extension for typical React imports
            rel_path = re.sub(r"\.(tsx|ts)$", "", rel_path)
            
            print(f"🔧 Fixed: '{original_path}' -> '{rel_path}' in {current_file.name}")
            return f"{prefix}{rel_path}'"

        return match.group(0)

    def _find_file_globally(self, basename: str) -> str:
        """Search the src directory for a file matching the basename."""
        # Clean basename (remove index if present)
        search_name = basename if basename != "index" else None
        if not search_name: return None

        for root, _, files in os.walk(self.src_root):
            for file in files:
                # Direct match (e.g., Button.tsx)
                if file == f"{search_name}.tsx" or file == f"{search_name}.ts":
                    return os.path.join(root, file)
                # Directory match with index (e.g., Dashboard/index.tsx)
                if os.path.basename(root) == search_name and file.startswith("index."):
                    return os.path.join(root, file)
        return None

if __name__ == "__main__":
    # Quick CLI test
    import sys
    if len(sys.argv) > 1:
        fixer = ImportFixer(sys.argv[1])
        fixer.fix_all_files()
