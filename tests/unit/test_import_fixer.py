"""Unit tests for ImportFixer."""
import unittest
import os
import shutil
from pathlib import Path
from tools.import_fixer import ImportFixer

class TestImportFixer(unittest.TestCase):
    def setUp(self):
        self.test_root = Path("output/test_import_fixer")
        if self.test_root.exists():
            shutil.rmtree(self.test_root)
        self.test_root.mkdir(parents=True)
        
        # Create a hierarchy
        # src/components/Button.tsx
        # src/pages/Dashboard.tsx (Broken import: ../Button)
        (self.test_root / "src/components").mkdir(parents=True)
        (self.test_root / "src/pages").mkdir(parents=True)
        
        self.button_file = self.test_root / "src/components/Button.tsx"
        self.button_file.write_text("export const Button = () => <button />")
        
        self.page_file = self.test_root / "src/pages/Dashboard.tsx"
        # This import is broken because it should be ../components/Button
        self.page_file.write_text("import { Button } from './Button';\nconst Page = () => <Button />")
        
        self.fixer = ImportFixer(str(self.test_root))

    def test_fix_broken_import(self):
        """Test that a broken relative import is repaired."""
        changed = self.fixer.fix_file(self.page_file)
        self.assertTrue(changed)
        
        new_content = self.page_file.read_text()
        self.assertIn("../components/Button", new_content)
        self.assertNotIn("'./Button'", new_content)

    def test_ignore_valid_import(self):
        """Test that a valid import is left alone."""
        # Create a valid import
        valid_file = self.test_root / "src/pages/Valid.tsx"
        valid_file.write_text("import { Button } from '../components/Button';")
        
        changed = self.fixer.fix_file(valid_file)
        self.assertFalse(changed)
        self.assertIn("../components/Button", valid_file.read_text())

    def tearDown(self):
        if self.test_root.exists():
            shutil.rmtree(self.test_root)

if __name__ == "__main__":
    unittest.main()
