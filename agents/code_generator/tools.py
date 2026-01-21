"""Testable helper functions for Code Generator Agent.

These are pure Python functions that handle file generation and template processing.
All functions are unit-testable independently of the PydanticAI agent.
"""
import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional


def create_project_directory(project_name: str, output_dir: str = "output") -> str:
    """Create project directory structure.

    Args:
        project_name: Kebab-case project name
        output_dir: Base directory for generated projects

    Returns:
        Absolute path to created project directory
    """
    # Resolve the output_dir to handle relative paths like "Projects"
    base_path = Path(output_dir).resolve()
    project_path = base_path / project_name

    # Create directory structure
    directories = [
        project_path,
        project_path / "src",
        project_path / "src" / "components",
        project_path / "src" / "components" / "atoms",
        project_path / "src" / "components" / "molecules",
        project_path / "src" / "components" / "organisms",
        project_path / "src" / "pages",
        project_path / "src" / "layouts",
        project_path / "src" / "contexts",
        project_path / "public",
    ]

    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)

    return str(project_path)


def render_template(template_path: str, variables: Dict[str, any]) -> str:
    """Render a template file with variable substitution.

    Simple mustache-style templating: {{variable_name}}

    Args:
        template_path: Path to template file
        variables: Dict of variables to substitute

    Returns:
        Rendered template content
    """
    with open(template_path, 'r') as f:
        content = f.read()

    # Simple variable substitution
    for key, value in variables.items():
        placeholder = f"{{{{{key}}}}}"
        content = content.replace(placeholder, str(value))

    return content


def generate_package_json(project_name: str, project_path: str) -> str:
    """Generate package.json from template.

    Args:
        project_name: Project name for package.json
        project_path: Absolute path to project directory

    Returns:
        Path to created package.json file
    """
    template_path = Path(__file__).parent.parent.parent / "templates" / "vite" / "package.json.template"
    content = render_template(str(template_path), {"project_name": project_name})

    output_path = Path(project_path) / "package.json"
    output_path.write_text(content)

    return str(output_path)


def copy_static_config_files(project_path: str) -> List[str]:
    """Copy static configuration files (vite.config.ts, tsconfig.json, etc.).

    Args:
        project_path: Absolute path to project directory

    Returns:
        List of created file paths
    """
    templates_dir = Path(__file__).parent.parent.parent / "templates" / "vite"
    project_dir = Path(project_path)

    config_files = [
        "vite.config.ts.template",
        "tsconfig.json.template",
        "tsconfig.node.json.template",
        "tailwind.config.js.template",
        "postcss.config.js.template",
        ".gitignore.template",
    ]

    created_files = []
    for config_file in config_files:
        source = templates_dir / config_file
        # Remove .template extension
        dest_name = config_file.replace(".template", "")
        dest = project_dir / dest_name

        if source.exists():
            shutil.copy(source, dest)
            created_files.append(str(dest))

    return created_files


def generate_index_html(project_name: str, project_path: str) -> str:
    """Generate index.html from template.

    Args:
        project_name: Project name for title
        project_path: Absolute path to project directory

    Returns:
        Path to created index.html file
    """
    template_path = Path(__file__).parent.parent.parent / "templates" / "vite" / "index.html.template"
    content = render_template(str(template_path), {"project_name": project_name})

    output_path = Path(project_path) / "index.html"
    output_path.write_text(content)

    return str(output_path)


def generate_main_tsx(project_path: str) -> str:
    """Generate src/main.tsx from template.

    Args:
        project_path: Absolute path to project directory

    Returns:
        Path to created main.tsx file
    """
    template_path = Path(__file__).parent.parent.parent / "templates" / "vite" / "main.tsx.template"

    with open(template_path, 'r') as f:
        content = f.read()

    output_path = Path(project_path) / "src" / "main.tsx"
    output_path.write_text(content)

    return str(output_path)


def generate_index_css(project_path: str) -> str:
    """Generate src/index.css from template.

    Args:
        project_path: Absolute path to project directory

    Returns:
        Path to created index.css file
    """
    template_path = Path(__file__).parent.parent.parent / "templates" / "vite" / "index.css.template"

    with open(template_path, 'r') as f:
        content = f.read()

    output_path = Path(project_path) / "src" / "index.css"
    output_path.write_text(content)

    return str(output_path)


def generate_app_tsx(routes: List[Dict[str, str]], project_path: str) -> str:
    """Generate src/App.tsx with routing configuration.

    Args:
        routes: List of route dicts with 'path' and 'component' keys
        project_path: Absolute path to project directory

    Returns:
        Path to created App.tsx file
    """
    print(f"🔍 DEBUG: generate_app_tsx received routes: {routes}")
    imports_map = {} # identifier -> import statement
    layout_groups = {}

    for route in routes:
        component = route.get('component', 'Home')
        path = route.get('path', '/')
        layout = route.get('layout')

        if layout:
            if layout not in layout_groups:
                layout_groups[layout] = []
            layout_groups[layout].append((path, component))
            imports_map[layout] = f"import {layout} from './layouts/{layout}'"
        else:
            if None not in layout_groups:
                layout_groups[None] = []
            layout_groups[None].append((path, component))

        # Only import from pages if the identifier isn't already used (e.g. by a layout)
        if component not in imports_map:
            imports_map[component] = f"import {component} from './pages/{component}'"

    imports_str = '\n'.join(sorted(list(imports_map.values())))
    
    routes_jsx = []
    
    # Process layout groups
    for layout, routes_list in layout_groups.items():
        if layout:
            routes_jsx.append(f'      <Route element={{<{layout} />}}>')
            for path, component in routes_list:
                routes_jsx.append(f'        <Route path="{path}" element={{<{component} />}} />')
            routes_jsx.append('      </Route>')
        else:
            for path, component in routes_list:
                routes_jsx.append(f'      <Route path="{path}" element={{<{component} />}} />')

    routes_str = '\n'.join(routes_jsx)

    content = f"""import {{ Routes, Route }} from 'react-router-dom'
{imports_str}

function App() {{
  return (
    <Routes>
{routes_str}
    </Routes>
  )
}}

export default App
"""

    output_path = Path(project_path) / "src" / "App.tsx"
    output_path.write_text(content)

    return str(output_path)


def generate_component(
    component_name: str,
    component_type: str,
    props: Optional[Dict[str, str]] = None,
    classes: str = "",
    project_path: str = "",
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a React component file.

    Args:
        component_name: PascalCase component name
        component_type: 'atom' | 'molecule' | 'organism'
        props: Optional dict of prop_name -> TypeScript type
        classes: Tailwind CSS classes for root element
        project_path: Absolute path to project directory

    Returns:
        Path to created component file
    """
    has_props = props is not None and len(props) > 0

    # Build props interface
    props_interface = ""
    prop_names = ""
    if has_props:
        props_list = [f"  {name}: {type_}" for name, type_ in props.items()]
        props_interface = f"""interface {component_name}Props {{
{chr(10).join(props_list)}
}}

"""
        prop_names = ", ".join(props.keys())

    # Build component
    component_params = f"{{ {prop_names} }}" if has_props else ""
    type_annotation = f"<{component_name}Props>" if has_props else ""

    if custom_jsx:
        # Check if custom_jsx is already a full file (contains imports or component definitions)
        if "import " in custom_jsx or "export default" in custom_jsx or f"const {component_name}" in custom_jsx:
            content = custom_jsx
        else:
            body_content = custom_jsx
            # Auto-detect needed imports based on JSX content
            additional_imports = ""
            if "<Link " in body_content or "<Link>" in body_content:
                additional_imports = "import { Link } from 'react-router-dom'\n"

            content = f"""import React from 'react'
{additional_imports}
{props_interface}const {component_name}: React.FC{type_annotation} = ({component_params}) => {{
  return (
{body_content}
  )
}}

export default {component_name}
"""
    else:
        body_content = f"""    <div className="{classes}" data-sentinel="placeholder">
      {{/* Component placeholder */}}
    </div>"""
        content = f"""import React from 'react'

{props_interface}const {component_name}: React.FC{type_annotation} = ({component_params}) => {{
  return (
{body_content}
  )
}}

export default {component_name}
"""

    # Determine output directory based on type
    if component_type in ["atom", "molecule", "organism"]:
        subdir = f"components/{component_type}s"
    else:
        subdir = "components"

    output_path = Path(project_path) / "src" / subdir / f"{component_name}.tsx"
    output_path.write_text(content)

    return str(output_path)


def generate_page(
    page_name: str,
    components: List[str],
    project_path: str,
    container_classes: str = "container mx-auto px-4 py-8",
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a page component file.

    Args:
        page_name: PascalCase page name (e.g., 'DashboardPage')
        components: List of component names used on this page
        project_path: Absolute path to project directory
        container_classes: Tailwind classes for page container

    Returns:
        Path to created page file
    """
    # Generate imports
    imports = []
    components_jsx = []
    for component in components:
        # Check atomic subdirectories
        component_path = ""
        for subdir in ["atoms", "molecules", "organisms"]:
            if (Path(project_path) / "src" / "components" / subdir / f"{component}.tsx").exists():
                component_path = f"../components/{subdir}/{component}"
                break
        
        if not component_path:
            component_path = f"../components/{component}"
            
        imports.append(f"import {component} from '{component_path}'")
        components_jsx.append(f"      <{component} />")

    imports_str = '\n'.join(imports) if imports else ""

    if custom_jsx:
        # Check if custom_jsx is already a full file
        if "import " in custom_jsx or "export default" in custom_jsx or f"const {page_name}" in custom_jsx:
            content = custom_jsx
        else:
            components_str = custom_jsx
            # Auto-detect needed imports based on JSX content
            additional_imports = ""
            if "<Link " in components_str or "<Link>" in components_str:
                additional_imports = "\nimport { Link } from 'react-router-dom'"

            content = f"""import React from 'react'
{imports_str}{additional_imports}

const {page_name}: React.FC = () => {{
  return (
{components_str}
  )
}}

export default {page_name}
"""
    else:
        components_str = f'    <div className="min-h-screen {container_classes}">\n'
        components_str += '\n'.join(components_jsx) if components_jsx else "      {/* Page content */}"
        components_str += '\n    </div>'
        content = f"""import React from 'react'
{imports_str}

const {page_name}: React.FC = () => {{
  return (
{components_str}
  )
}}

export default {page_name}
"""

    output_path = Path(project_path) / "src" / "pages" / f"{page_name}.tsx"
    output_path.write_text(content)

    return str(output_path)


def generate_layout(
    layout_name: str,
    project_path: str,
    layout_type: str = "main",
    custom_jsx: Optional[str] = None,
) -> str:
    """Generate a layout wrapper component.

    Args:
        layout_name: PascalCase layout name (e.g., 'MainLayout')
        project_path: Absolute path to project directory
        layout_type: 'main' | 'auth' (determines styling)

    Returns:
        Path to created layout file
    """
    templates_dir = Path(__file__).parent.parent.parent / "templates" / "layouts"

    template_file = f"{layout_name}.tsx.template"
    template_path = templates_dir / template_file

    if template_path.exists():
        with open(template_path, 'r') as f:
            content = f.read()
    else:
        # Fallback: generate basic layout
        bg_classes = "bg-gray-50" if layout_type == "main" else "bg-gradient-to-br from-blue-50 to-indigo-100"
        
        if custom_jsx:
            body_content = custom_jsx
        else:
            body_content = f"""    <div className="min-h-screen {bg_classes}">
      <main className="container mx-auto px-4 py-8">
        <Outlet />
      </main>
    </div>"""

        content = f"""import React from 'react'
import {{ Outlet }} from 'react-router-dom'

const {layout_name}: React.FC = () => {{
  return (
{body_content}
  )
}}

export default {layout_name}
"""

    output_path = Path(project_path) / "src" / "layouts" / f"{layout_name}.tsx"
    output_path.write_text(content)

    return str(output_path)


def scaffold_vite_project(project_name: str, routes: List[Dict[str, str]], output_dir: str = "output") -> Dict[str, any]:
    """Complete Vite project scaffolding.

    This is the main orchestration function that creates the entire project structure.

    Args:
        project_name: Kebab-case project name
        routes: List of route specifications
        output_dir: Base directory for the project

    Returns:
        Dict with 'project_path' and 'generated_files' keys
    """
    print(f"🔍 DEBUG: scaffold_vite_project started for {project_name}")
    # Create project directory
    project_path = create_project_directory(project_name, output_dir=output_dir)
    print(f"🔍 DEBUG: project_path: {project_path}")

    generated_files = []

    # Generate configuration files
    print("🔍 DEBUG: generating config files...")
    generated_files.append(generate_package_json(project_name, project_path))
    generated_files.extend(copy_static_config_files(project_path))

    # Generate HTML and entry files
    print("🔍 DEBUG: generating html and entry files...")
    generated_files.append(generate_index_html(project_name, project_path))
    generated_files.append(generate_main_tsx(project_path))
    generated_files.append(generate_index_css(project_path))

    # Generate App.tsx with routing
    print(f"🔍 DEBUG: generating app router with {len(routes)} routes...")
    generated_files.append(generate_app_tsx(routes, project_path))

    print(f"✅ DEBUG: scaffold_vite_project complete for {project_name}")
    return {
        "project_path": project_path,
        "generated_files": generated_files,
    }
