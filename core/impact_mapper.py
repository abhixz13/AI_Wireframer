"""Impact Mapper - Brain for Phase 4 Surgical Synthesis."""
from typing import List, Set
from core.models import ProjectState, ModularEpic, ImpactReport

class ImpactMapper:
    """Calculates the 'Blast Radius' of proposed changes against frozen state."""

    # Commonly known 'Connector' files that often need recurring wiring
    GLOBAL_CONNECTORS = {
        "src/App.tsx",
        "src/main.tsx",
        "src/routes.tsx",
        "src/layouts/MainLayout.tsx",
        "src/components/organisms/Sidebar.tsx",
        "src/components/organisms/Navbar.tsx",
        "src/context/AuthContext.tsx",
        "src/store/index.ts"
    }

    def __init__(self, state: ProjectState):
        self.state = state
        self.frozen_files = set(state.get_frozen_files())

    def assess_epic_impact(self, epic: ModularEpic) -> ImpactReport:
        """Analyze an epic and identify which frozen files it might need to touch."""
        active_targets = set(epic.files)
        impacted_frozen = []
        
        # 1. Direct Collision Check: Is the epic trying to 'own' a frozen file?
        collisions = active_targets.intersection(self.frozen_files)
        impacted_frozen.extend(list(collisions))
        
        # 2. Connector Check: Does this epic need wiring into global files?
        # For Phase 4, we assume every epic needs some wiring unless it's a pure utility
        for connector in self.GLOBAL_CONNECTORS:
            if connector in self.frozen_files and connector not in active_targets:
                impacted_frozen.append(connector)
        
        # De-duplicate
        impacted_frozen = list(set(impacted_frozen))
        
        # Calculate Risk Score
        risk = "low"
        if len(collisions) > 0:
            risk = "high" # Direct refactoring of frozen code is high risk
        elif len(impacted_frozen) > 2:
            risk = "medium" # Wiring into many connectors is medium risk
            
        reasoning = self._generate_reasoning(collisions, impacted_frozen)
        
        return ImpactReport(
            active_target_files=list(active_targets),
            frozen_impacts=impacted_frozen,
            risk_score=risk,
            reasoning=reasoning
        )

    def _generate_reasoning(self, collisions: Set[str], impacts: List[str]) -> str:
        """Human-readable explanation of the blast radius."""
        if not collisions and not impacts:
            return "No impact on frozen files detected. This appears to be a pure additive change."
            
        parts = []
        if collisions:
            parts.append(f"CRITICAL: targets {len(collisions)} already FROZEN files for modification.")
        
        connectors = [f for f in impacts if f in self.GLOBAL_CONNECTORS]
        if connectors:
            parts.append(f"WIRING: Requires integration into {len(connectors)} global connectors.")
            
        return " ".join(parts)
