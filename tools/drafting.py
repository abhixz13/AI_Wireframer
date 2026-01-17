"""Drafting Tool - Generates HTML previews from ProjectPlan."""
import json
from pathlib import Path
from typing import List, Dict, Any
import webbrowser

from core.models import ProjectPlan, RouteSpec, ComponentHierarchy, ThemeTokens

def generate_preview_html(plan: ProjectPlan, output_dir: Path) -> Path:
    """Generate a standalone HTML preview file from a ProjectPlan.
    
    Args:
        plan: The ProjectPlan to visualize
        output_dir: Directory to save the preview file
        
    Returns:
        Path to the generated HTML file
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    preview_path = output_dir / "preview.html"
    
    html_content = _build_html_document(plan)
    
    with open(preview_path, "w") as f:
        f.write(html_content)
    
    # Auto-open in browser (optional, can be controlled by orchestrator)
    # webbrowser.open(f"file://{preview_path.absolute()}")
    
    return preview_path

def _build_html_document(plan: ProjectPlan) -> str:
    """Build the full HTML document string."""
    theme = plan.theme
    
    return f"""<!DOCTYPE html>
<html lang="en" class="h-full bg-gray-50">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{plan.project_name} - Vision Preview</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {{
            theme: {{
                extend: {{
                    colors: {{
                        primary: '{theme.primary_color}',
                        secondary: '{theme.secondary_color}',
                    }},
                    borderRadius: {{
                        'custom': '{theme.border_radius}',
                    }}
                }}
            }}
        }}
    </script>
    <style>
        :root {{
            --primary: {theme.primary_color};
            --secondary: {theme.secondary_color};
            --bg-color: {theme.background_color};
            --text-color: {theme.text_color};
            --font-family: {theme.font_family};
        }}
        body {{
            font-family: var(--font-family);
            background-color: var(--bg-color);
            color: var(--text-color);
        }}
    </style>
</head>
<body class="h-full font-sans antialiased text-gray-900">
    <div class="flex min-h-screen overflow-hidden">
        <!-- Sidebar Navigation -->
        {_generate_navigation_sidebar(plan.routes)}
        
        <!-- Main Content -->
        <main class="flex-1 overflow-y-auto bg-gray-50 pt-16 lg:pt-0">
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
                <header class="mb-12 border-b border-gray-200 pb-8">
                    <div class="flex items-center justify-between">
                        <div>
                            <h1 class="text-4xl font-extrabold tracking-tight text-gray-900 sm:text-5xl">
                                {plan.project_name}
                            </h1>
                            <p class="mt-4 text-xl text-gray-500 max-w-3xl">
                                {plan.reasoning_summary}
                            </p>
                        </div>
                        <div class="hidden sm:block">
                            <span class="inline-flex items-center px-4 py-2 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                                Vision Preview v1.0
                            </span>
                        </div>
                    </div>
                </header>

                <!-- Page Previews Section -->
                <section id="pages" class="mb-20">
                    <div class="flex items-center mb-8">
                        <div class="h-8 w-1 bg-blue-600 rounded-full mr-4"></div>
                        <h2 class="text-3xl font-bold text-gray-900">Application Routes</h2>
                    </div>
                    {_generate_page_previews(plan.routes)}
                </section>

                <!-- Component Manifest Section -->
                <section id="components" class="mb-20">
                    <div class="flex items-center mb-8">
                        <div class="h-8 w-1 bg-purple-600 rounded-full mr-4"></div>
                        <h2 class="text-3xl font-bold text-gray-900">Component Hierarchy</h2>
                    </div>
                    {_generate_component_manifest(plan.components)}
                </section>

                <!-- Theme Tokens Section -->
                <section id="theme" class="mb-20">
                    <div class="flex items-center mb-8">
                        <div class="h-8 w-1 bg-pink-600 rounded-full mr-4"></div>
                        <h2 class="text-3xl font-bold text-gray-900">Design System Tokens</h2>
                    </div>
                    {_generate_theme_preview(theme)}
                </section>
            </div>
            
            <footer class="bg-white border-t border-gray-200 py-12 mt-20">
                <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center text-gray-500">
                    <p>© 2026 Antigravity - AI-Powered Prototype Lab</p>
                </div>
            </footer>
        </main>
    </div>
    
    <script>
        // Simple mobile menu toggle or interactivity if needed
        console.log("Antigravity Preview Loaded");
    </script>
</body>
</html>
"""

def _generate_navigation_sidebar(routes: List[RouteSpec]) -> str:
    """Generate the sidebar navigation items."""
    nav_items = ""
    for route in routes:
        nav_items += f"""
        <a href="#{route.component}" class="group flex items-center px-2 py-3 text-sm font-medium rounded-md text-gray-600 hover:bg-gray-100 hover:text-gray-900 transition-colors">
            <svg class="mr-3 h-5 w-5 text-gray-400 group-hover:text-gray-500" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" />
            </svg>
            {route.path} ({route.component})
        </a>
        """
    
    return f"""
    <aside class="hidden lg:flex lg:flex-shrink-0">
        <div class="flex flex-col w-72 border-r border-gray-200 bg-white">
            <div class="flex-1 flex flex-col pt-5 pb-4 overflow-y-auto">
                <div class="flex items-center flex-shrink-0 px-4 mb-10">
                    <div class="h-10 w-10 bg-blue-600 rounded-xl flex items-center justify-center text-white font-bold text-2xl shadow-lg">
                        A
                    </div>
                    <span class="ml-3 text-xl font-bold tracking-tight text-gray-900">Antigravity</span>
                </div>
                <nav class="mt-5 flex-1 px-4 space-y-1">
                    <div class="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2 px-2">Navigation</div>
                    {nav_items}
                    
                    <div class="pt-8 text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2 px-2">System</div>
                    <a href="#pages" class="group flex items-center px-2 py-2 text-sm font-medium rounded-md text-gray-600 hover:bg-gray-100">Routes</a>
                    <a href="#components" class="group flex items-center px-2 py-2 text-sm font-medium rounded-md text-gray-600 hover:bg-gray-100">Components</a>
                    <a href="#theme" class="group flex items-center px-2 py-2 text-sm font-medium rounded-md text-gray-600 hover:bg-gray-100">Theme</a>
                </nav>
            </div>
        </div>
    </aside>
    """

def _generate_page_previews(routes: List[RouteSpec]) -> str:
    """Generate a grid display of defined pages."""
    cards = ""
    for route in routes:
        cards += f"""
        <div id="{route.component}" class="relative bg-white rounded-2xl shadow-sm border border-gray-200 overflow-hidden hover:shadow-md transition-shadow">
            <div class="p-8">
                <div class="flex items-center justify-between mb-4">
                    <h3 class="text-xl font-bold text-gray-900">{route.component}</h3>
                    <span class="inline-flex items-center px-3 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                        {route.path}
                    </span>
                </div>
                <div class="aspect-video bg-gray-100 rounded-xl flex items-center justify-center border-2 border-dashed border-gray-300">
                    <div class="text-center text-gray-400">
                        <p class="font-medium">Wireframe Preview</p>
                        <p class="text-sm">Layout: {route.layout}</p>
                    </div>
                </div>
                <div class="mt-6 flex items-center text-sm text-gray-500">
                    <svg class="flex-shrink-0 mr-1.5 h-5 w-5 text-gray-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                        <path fill-rule="evenodd" d="M5 9V7a5 5 0 0110 0v2a2 2 0 012 2v5a2 2 0 01-2 2H5a2 2 0 01-2-2v-5a2 2 0 012-2zm8-2v2H7V7a3 3 0 016 0z" clip-rule="evenodd" />
                    </svg>
                    { "Requires Authentication" if route.requires_auth else "Public Route" }
                </div>
            </div>
        </div>
        """
    
    return f"""
    <div class="grid grid-cols-1 md:grid-cols-2 gap-8">
        {cards}
    </div>
    """

def _generate_component_manifest(components: ComponentHierarchy) -> str:
    """Generate an accordion or list view of components by level."""
    
    def render_list(items: List[str], color: str):
        if not items:
            return '<p class="text-sm text-gray-400 italic">None defined</p>'
        
        lis = ""
        for item in items:
            lis += f'<li class="flex items-center py-2"><span class="h-2 w-2 rounded-full {color} mr-3"></span>{item}</li>'
        return f'<ul class="divide-y divide-gray-100 text-sm text-gray-600">{lis}</ul>'

    sections = [
        ("Organisms", components.organisms, "bg-red-500"),
        ("Molecules", components.molecules, "bg-yellow-500"),
        ("Atoms", components.atoms, "bg-green-500"),
        ("Layouts", components.layouts, "bg-blue-500")
    ]
    
    html = '<div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">'
    for title, items, color in sections:
        html += f"""
        <div class="bg-white rounded-xl p-6 border border-gray-200">
            <h3 class="text-lg font-semibold text-gray-900 mb-4">{title}</h3>
            {render_list(items, color)}
        </div>
        """
    html += '</div>'
    
    return html

def _generate_theme_preview(theme: ThemeTokens) -> str:
    """Generate a visual preview of the project theme."""
    return f"""
    <div class="bg-white rounded-2xl shadow-sm border border-gray-200 p-8">
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-12">
            <!-- Colors -->
            <div>
                <h4 class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-6">Color Palette</h4>
                <div class="space-y-4">
                    <div class="flex items-center">
                        <div class="h-12 w-12 rounded-lg bg-[{theme.primary_color}] shadow-inner border border-gray-100" style="background-color: {theme.primary_color}"></div>
                        <div class="ml-4">
                            <p class="text-sm font-bold text-gray-900">Primary</p>
                            <p class="text-xs text-gray-500 lowercase">{theme.primary_color}</p>
                        </div>
                    </div>
                    <div class="flex items-center">
                        <div class="h-12 w-12 rounded-lg shadow-inner border border-gray-100" style="background-color: {theme.secondary_color}"></div>
                        <div class="ml-4">
                            <p class="text-sm font-bold text-gray-900">Secondary</p>
                            <p class="text-xs text-gray-500 lowercase">{theme.secondary_color}</p>
                        </div>
                    </div>
                </div>
            </div>
            
            <!-- Typography -->
            <div>
                <h4 class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-6">Typography</h4>
                <div class="space-y-2">
                    <p class="text-sm text-gray-500 mb-2 font-mono">Font: {theme.font_family}</p>
                    <p class="text-3xl font-bold" style="font-family: {theme.font_family}">Abc 123</p>
                    <p class="text-lg" style="font-family: {theme.font_family}">The quick brown fox jumps over the lazy dog.</p>
                </div>
            </div>
            
            <!-- Effects -->
            <div>
                <h4 class="text-sm font-semibold text-gray-400 uppercase tracking-wider mb-6">Visual Traits</h4>
                <div class="space-y-4">
                    <div class="flex items-center justify-between">
                        <span class="text-sm text-gray-600">Border Radius</span>
                        <div class="h-8 w-16 bg-gray-100 border-2 border-gray-300 {theme.border_radius}"></div>
                    </div>
                    <div class="flex items-center justify-between">
                        <span class="text-sm text-gray-600">Dark Mode Support</span>
                        <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium {'bg-indigo-100 text-indigo-800' if theme.dark_mode else 'bg-gray-100 text-gray-800'}">
                            { "Enabled" if theme.dark_mode else "Disabled" }
                        </span>
                    </div>
                    <div class="flex items-center justify-between">
                        <span class="text-sm text-gray-600">Spacing Scale</span>
                        <span class="text-sm font-mono text-gray-900">Base {theme.spacing_unit}</span>
                    </div>
                </div>
            </div>
        </div>
    </div>
    """
