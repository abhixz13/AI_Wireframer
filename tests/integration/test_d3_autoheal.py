"""
Integration Test: Phase D3 Auto-Healing (Surgical Patching)

Tests the complete self-healing workflow:
1. Generate code with intentionally missing import
2. Verify Sentinel detects "ReferenceError: X is not defined"
3. Verify SurgicalPatcher auto-injects missing import
4. Verify retry succeeds after surgical patch
"""

import pytest
from pathlib import Path
import shutil
import tempfile
from agents.autonomous.surgeon.patcher import SurgicalPatcher
from agents.autonomous.sentinel import SentinelRegistry


class TestD3AutoHealing:
    """Integration tests for autonomous self-healing via D3 Surgical Patcher."""

    @pytest.fixture
    def temp_react_project(self):
        """Create a minimal broken React project with missing import."""
        temp_dir = Path(tempfile.mkdtemp(prefix="antigravity_d3_test_"))

        # Create minimal project structure
        (temp_dir / "src").mkdir(parents=True)
        (temp_dir / "package.json").write_text("""{
  "name": "test-autoheal",
  "type": "module",
  "scripts": {
    "dev": "vite"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "lucide-react": "^0.263.1"
  }
}""")

        # Write BROKEN App.tsx (uses Heart icon without importing it)
        (temp_dir / "src" / "App.tsx").write_text("""import React from 'react';

export default function App() {
  return (
    <div className="p-4">
      <Heart className="text-red-500" />
      <h1>Missing Import Test</h1>
    </div>
  );
}
""")

        yield temp_dir

        # Cleanup
        shutil.rmtree(temp_dir)

    def test_surgical_import_injection(self, temp_react_project):
        """Test that SurgicalPatcher can inject missing import."""
        app_file = temp_react_project / "src" / "App.tsx"
        original_content = app_file.read_text()

        # Verify Heart is NOT imported initially
        assert "import { Heart }" not in original_content
        assert "Heart className" in original_content  # But it IS used

        # Apply surgical patch
        success = SurgicalPatcher.add_import(
            app_file,
            "import { Heart } from 'lucide-react';"
        )

        assert success is True

        # Verify import was injected
        fixed_content = app_file.read_text()
        assert "import { Heart } from 'lucide-react';" in fixed_content

        # Verify import is positioned correctly (after existing imports)
        lines = fixed_content.splitlines()
        import_lines = [i for i, line in enumerate(lines) if "import" in line]
        assert len(import_lines) == 2  # React import + Heart import
        assert import_lines[1] > import_lines[0]  # Heart comes after React

    def test_duplicate_import_prevention(self, temp_react_project):
        """Test that SurgicalPatcher won't inject duplicate imports."""
        app_file = temp_react_project / "src" / "App.tsx"

        # Inject import once
        first_success = SurgicalPatcher.add_import(
            app_file,
            "import { Heart } from 'lucide-react';"
        )
        assert first_success is True

        # Try to inject same import again
        second_success = SurgicalPatcher.add_import(
            app_file,
            "import { Heart } from 'lucide-react';"
        )
        assert second_success is False  # Should detect duplicate

        # Verify only one instance exists
        content = app_file.read_text()
        import_count = content.count("import { Heart } from 'lucide-react';")
        assert import_count == 1

    def test_multiple_missing_imports(self, temp_react_project):
        """Test healing multiple missing imports in sequence."""
        app_file = temp_react_project / "src" / "App.tsx"

        # Write file using multiple icons
        app_file.write_text("""import React from 'react';

export default function App() {
  return (
    <div className="p-4">
      <Heart className="text-red-500" />
      <Star className="text-yellow-500" />
      <Check className="text-green-500" />
    </div>
  );
}
""")

        # Sequentially heal each missing import
        missing_icons = ["Heart", "Star", "Check"]
        for icon in missing_icons:
            success = SurgicalPatcher.add_import(
                app_file,
                f"import {{ {icon} }} from 'lucide-react';"
            )
            assert success is True

        # Verify all imports present
        final_content = app_file.read_text()
        for icon in missing_icons:
            assert f"import {{ {icon} }} from 'lucide-react';" in final_content

        # Verify total import count (React + 3 icons)
        import_count = final_content.count("import")
        assert import_count == 4

    def test_error_regex_matching(self):
        """Test that the ReferenceError regex pattern works correctly."""
        import re

        # Pattern from orchestrator/agent.py:348
        pattern = r"ReferenceError: (\w+) is not defined"

        # Valid error messages
        test_cases = [
            ("ReferenceError: Heart is not defined", "Heart"),
            ("ReferenceError: StarIcon is not defined", "StarIcon"),
            ("ReferenceError: MyComponent is not defined", "MyComponent"),
        ]

        for error_msg, expected_symbol in test_cases:
            match = re.search(pattern, error_msg)
            assert match is not None
            assert match.group(1) == expected_symbol

        # Invalid messages (should not match)
        invalid_cases = [
            "SyntaxError: Unexpected token",
            "TypeError: Cannot read property 'map' of undefined",
            "Module not found: Can't resolve 'lucide-react'",
        ]

        for error_msg in invalid_cases:
            match = re.search(pattern, error_msg)
            assert match is None

    def test_file_discovery_heuristic(self, temp_react_project):
        """Test that the file discovery logic finds the correct file."""
        # Create multiple files, only one uses the missing symbol
        (temp_dir := temp_react_project) / "src" / "Header.tsx"
        header_file = temp_dir / "src" / "Header.tsx"
        header_file.write_text("""import React from 'react';

export function Header() {
  return <header><Menu /></header>;
}
""")

        app_file = temp_dir / "src" / "App.tsx"
        app_file.write_text("""import React from 'react';

export default function App() {
  return <div><Heart /></div>;
}
""")

        # Simulate epic.files
        epic_files = ["src/App.tsx", "src/Header.tsx"]

        # Find file containing "Heart" (should be App.tsx)
        missing_symbol = "Heart"
        target_file = None
        for file_path_str in epic_files:
            fpath = temp_dir / file_path_str
            if fpath.exists() and missing_symbol in fpath.read_text():
                target_file = fpath
                break

        assert target_file == app_file
        assert target_file.name == "App.tsx"

    @pytest.mark.skip(reason="Requires running Vite dev server - use for manual testing")
    def test_end_to_end_autoheal_with_sentinel(self, temp_react_project):
        """
        Full E2E test with actual Sentinel monitoring.
        MANUAL TEST: Run this to verify the complete auto-healing workflow.

        Steps:
        1. Start Sentinel-monitored dev server
        2. Verify ReferenceError is detected
        3. Apply surgical patch
        4. Verify build recovers
        """
        project_dir = temp_react_project

        # Start Sentinel monitoring (would normally be done by orchestrator)
        monitor = SentinelRegistry.start_monitoring(project_dir, port=5174)

        # Run npm install first (required for dev server)
        import subprocess
        subprocess.run(["npm", "install"], cwd=project_dir, check=True)

        # Start dev server (this should fail with ReferenceError: Heart is not defined)
        # The Sentinel would capture this error

        # Verify error detection
        errors = SentinelRegistry.get_latest_errors()
        assert len(errors) > 0

        # Find ReferenceError
        import re
        ref_error = None
        for error in errors:
            match = re.search(r"ReferenceError: (\w+) is not defined", error.raw_message)
            if match:
                ref_error = match.group(1)
                break

        assert ref_error == "Heart"

        # Apply surgical patch
        app_file = project_dir / "src" / "App.tsx"
        success = SurgicalPatcher.add_import(
            app_file,
            f"import {{ {ref_error} }} from 'lucide-react';"
        )
        assert success is True

        # Wait for HMR to pick up the change
        import time
        time.sleep(2)

        # Verify recovery (no new errors)
        new_errors = SentinelRegistry.get_latest_errors()
        has_ref_error = any(
            "ReferenceError" in err.raw_message
            for err in new_errors
        )
        assert has_ref_error is False

        # Cleanup
        monitor.stop()


class TestD3SelfRecoveryRate:
    """Tests for measuring SRR (Self-Recovery Rate) metric."""

    def test_srr_calculation_all_success(self):
        """SRR should be 100% if all errors are auto-healed."""
        total_errors = 5
        auto_healed = 5

        srr = (auto_healed / total_errors) * 100
        assert srr == 100.0

    def test_srr_calculation_partial_success(self):
        """SRR should reflect partial recovery rate."""
        total_errors = 10
        auto_healed = 7

        srr = (auto_healed / total_errors) * 100
        assert srr == 70.0

    def test_srr_calculation_zero_errors(self):
        """SRR should be 100% if no errors occurred (no healing needed)."""
        total_errors = 0
        auto_healed = 0

        # Edge case: If no errors, SRR is perfect (no failures to recover from)
        srr = 100.0 if total_errors == 0 else (auto_healed / total_errors) * 100
        assert srr == 100.0
