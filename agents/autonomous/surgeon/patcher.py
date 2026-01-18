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
