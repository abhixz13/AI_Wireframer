from pathlib import Path
from typing import List, Optional, Tuple
import re

class SurgicalPatcher:
    """
    Performs precise, line-level modifications to source code
    without regenerating the entire file.
    """

    @staticmethod
    def add_import(file_path: Path, import_statement: str) -> bool:
        """
        Injects an import statement at the top of the file.
        Detects existing imports to place it correctly.
        """
        content = file_path.read_text()
        
        # Check if already imported
        if import_statement.strip() in content:
            return False

        lines = content.splitlines()
        last_import_idx = -1
        
        # Find the last import line
        for i, line in enumerate(lines):
            if line.strip().startswith("import "):
                last_import_idx = i
            elif line.strip() and not line.strip().startswith("//") and last_import_idx != -1:
                # Stop at first non-comment, non-empty line after imports
                break
        
        # Insert after last import, or at top if none
        insert_pos = last_import_idx + 1 if last_import_idx != -1 else 0
        lines.insert(insert_pos, import_statement)
        
        file_path.write_text("\n".join(lines))
        return True

    @staticmethod
    def replace_block(file_path: Path, start_marker: str, end_marker: str, new_content: str) -> bool:
        """
        Replaces content between two unique markers.
        Useful for updating specific sections like Routes or Sidebar items.
        
        Markers can be comments like:
        // @antigravity:routes
        ...
        // @antigravity:routes-end
        """
        content = file_path.read_text()
        
        # Regex to find the block
        # We look for the markers, capturing everything in between
        pattern = re.compile(
            re.escape(start_marker) + r"(.*?)" + re.escape(end_marker),
            re.DOTALL
        )
        
        if not pattern.search(content):
            return False
            
        # Replace the group 1 (content between markers) with new content
        # We need to reconstruct the string carefully
        new_full_content = pattern.sub(
            f"{start_marker}\n{new_content}\n{end_marker}",
            content
        )
        
        if new_full_content == content:
            return False
            
        file_path.write_text(new_full_content)
        return True

    @staticmethod
    def remove_duplicate_import(file_path: Path, identifier: str) -> bool:
        """
        Removes redundant import declarations for a specific identifier.
        Keeps the first occurrence (usually the layout or main component).
        """
        content = file_path.read_text()
        lines = content.splitlines()
        
        found_first = False
        new_lines = []
        modified = False
        
        # Pattern to match import { ident } or import ident from
        pattern = re.compile(rf"import\s+{{?\s*{identifier}\s*}}?\s+from")
        
        for line in lines:
            if pattern.search(line):
                if not found_first:
                    found_first = True
                    new_lines.append(line)
                else:
                    # Duplicate found!
                    modified = True
                    continue
            else:
                new_lines.append(line)
        
        if modified:
            file_path.write_text("\n".join(new_lines))
            return True
        return False

    @staticmethod
    def relocate_import(file_path: Path, invalid_import: str, project_root: Path) -> bool:
        """
        Finds the correct path for a failing import and updates the file.
        Example: if './pages/MainLayout' is wrong, searches for 'MainLayout.tsx'
        and updates it to './layouts/MainLayout'.
        """
        import os
        filename = Path(invalid_import).name
        if not filename.endswith(".tsx") and not filename.endswith(".ts"):
            filename += ".tsx" # Assume TSX for our stack
            
        target_path = None
        # Search src directory for the file
        for root, dirs, files in os.walk(project_root / "src"):
            if filename in files:
                target_path = Path(root) / filename
                break
        
        if not target_path:
            return False
            
        # Calculate new relative path
        rel_path = os.path.relpath(target_path.parent, file_path.parent)
        new_import_path = os.path.join(rel_path, target_path.stem)
        if not new_import_path.startswith("."):
            new_import_path = "./" + new_import_path
            
        content = file_path.read_text()
        new_content = content.replace(invalid_import, new_import_path)
        
        if new_content != content:
            file_path.write_text(new_content)
            return True
        return False

    @staticmethod
    def apply_diff_patch(file_path: Path, search_block: str, replace_block: str) -> bool:
        """
        Naive text replacement for a specific block of code.
        The search_block must match EXACTLY (including whitespace).
        """
        content = file_path.read_text()
        
        if search_block not in content:
            # TODO: Add fuzzy matching or whitespace normalization
            return False
            
        new_content = content.replace(search_block, replace_block)
        file_path.write_text(new_content)
        return True
