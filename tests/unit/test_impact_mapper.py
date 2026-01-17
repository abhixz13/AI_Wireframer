"""Tests for ImpactMapper."""
import unittest
from core.models import ProjectState, ModularEpic, EpicStatus
from core.impact_mapper import ImpactMapper

class TestImpactMapper(unittest.TestCase):
    def setUp(self):
        self.state = ProjectState(project_name="TestProject")
        # Add a frozen epic
        frozen_epic = ModularEpic(
            id="EPIC_01",
            name="Frozen Epic",
            description="Test",
            status=EpicStatus.FROZEN,
            files=["src/App.tsx", "src/components/Button.tsx"]
        )
        self.state.add_epic(frozen_epic)
        self.mapper = ImpactMapper(self.state)

    def test_additive_impact(self):
        """Test impact of a purely new feature."""
        new_epic = ModularEpic(
            id="EPIC_02",
            name="New Feature",
            description="Test",
            files=["src/pages/NewPage.tsx"]
        )
        report = self.mapper.assess_epic_impact(new_epic)
        
        # Should detect App.tsx because it's a frozen connector
        self.assertIn("src/App.tsx", report.frozen_impacts)
        self.assertEqual(report.risk_score, "low")

    def test_collision_impact(self):
        """Test impact when trying to modify a frozen file."""
        new_epic = ModularEpic(
            id="EPIC_02",
            name="Refactoring",
            description="Test",
            files=["src/components/Button.tsx"]
        )
        report = self.mapper.assess_epic_impact(new_epic)
        
        self.assertIn("src/components/Button.tsx", report.frozen_impacts)
        self.assertEqual(report.risk_score, "high")

if __name__ == "__main__":
    unittest.main()
