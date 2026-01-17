from pathlib import Path
from core.models import ProjectPlan, RouteSpec, ComponentHierarchy, ThemeTokens
from tools.drafting import generate_preview_html
import shutil

# 1. Create a Realistic Demo Plan
demo_plan = ProjectPlan(
    project_name="CryptoTracker-Pro",
    reasoning_summary="A professional cryptocurrency dashboard enabling users to track real-time prices, manage their portfolio, and analyze market trends with advanced charting visualization.",
    routes=[
        RouteSpec(path="/", component="LandingPage", layout="PublicLayout"),
        RouteSpec(path="/dashboard", component="DashboardPage", layout="AppLayout", requires_auth=True),
        RouteSpec(path="/wallet", component="WalletPage", layout="AppLayout", requires_auth=True),
        RouteSpec(path="/settings", component="SettingsPage", layout="AppLayout", requires_auth=True),
    ],
    components=ComponentHierarchy(
        layouts=["PublicLayout", "AppLayout"],
        pages=[{"name": "DashboardPage", "imports": []}],
        organisms=["SidebarNav", "TopBar", "MarketTable", "PortfolioSummary"],
        molecules=["PriceCard", "UserDropdown", "SearchBar", "FilterGroup"],
        atoms=["Button", "Badge", "Avatar", "IconButton", "Toggle"]
    ),
    theme=ThemeTokens(
        primary_color="violet-600",
        secondary_color="slate-800",
        background_color="slate-50",
        border_radius="rounded-xl",
        font_family="Inter, sans-serif",
        dark_mode=True
    )
)

# 2. Generate the Preview
output_dir = Path("output/demo")
print(f"Generating preview in {output_dir}...")

file_path = generate_preview_html(demo_plan, output_dir)

print(f"\nSUCCESS! Preview generated at:\n{file_path.absolute()}")
print("\nYou can now open this file in your browser to see the Drafting Tool in action.")
