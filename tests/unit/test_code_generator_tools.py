"""Unit tests for Code Generator Agent tools.

Test coverage target: >80%
Run with: pytest tests/unit/test_code_generator_tools.py -v --cov=agents/code_generator/tools
"""
import sys
import tempfile
import shutil
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

# Import tools directly to avoid agent initialization (requires API key)
import importlib.util
spec = importlib.util.spec_from_file_location(
    "tools",
    Path(__file__).parent.parent.parent / "agents" / "code_generator" / "tools.py"
)
tools = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tools)

create_project_directory = tools.create_project_directory
render_template = tools.render_template
generate_package_json = tools.generate_package_json
copy_static_config_files = tools.copy_static_config_files
generate_index_html = tools.generate_index_html
generate_main_tsx = tools.generate_main_tsx
generate_index_css = tools.generate_index_css
generate_app_tsx = tools.generate_app_tsx
generate_component = tools.generate_component
generate_page = tools.generate_page
generate_layout = tools.generate_layout
scaffold_vite_project = tools.scaffold_vite_project


class TestCreateProjectDirectory:
    """Tests for create_project_directory function."""

    def test_creates_directory_structure(self, tmp_path):
        """Test that project directory structure is created correctly."""
        project_path = create_project_directory("test-project", str(tmp_path))

        # Check main directories exist
        assert Path(project_path).exists()
        assert (Path(project_path) / "src").exists()
        assert (Path(project_path) / "src" / "components").exists()
        assert (Path(project_path) / "src" / "pages").exists()
        assert (Path(project_path) / "src" / "layouts").exists()
        assert (Path(project_path) / "src" / "contexts").exists()
        assert (Path(project_path) / "public").exists()

    def test_returns_absolute_path(self, tmp_path):
        """Test that returned path is absolute."""
        project_path = create_project_directory("test-project", str(tmp_path))
        assert Path(project_path).is_absolute()

    def test_handles_existing_directory(self, tmp_path):
        """Test that function handles existing directories gracefully."""
        # Create directory first time
        project_path1 = create_project_directory("test-project", str(tmp_path))
        # Create again - should not raise error
        project_path2 = create_project_directory("test-project", str(tmp_path))
        assert project_path1 == project_path2


class TestRenderTemplate:
    """Tests for render_template function."""

    def test_simple_variable_substitution(self, tmp_path):
        """Test basic variable substitution in templates."""
        # Create a test template
        template_path = tmp_path / "test.template"
        template_path.write_text("Project: {{project_name}}")

        result = render_template(str(template_path), {"project_name": "my-app"})
        assert result == "Project: my-app"

    def test_multiple_variables(self, tmp_path):
        """Test multiple variable substitutions."""
        template_path = tmp_path / "test.template"
        template_path.write_text("{{name}} - {{version}}")

        result = render_template(
            str(template_path),
            {"name": "test-app", "version": "1.0.0"}
        )
        assert result == "test-app - 1.0.0"

    def test_no_variables(self, tmp_path):
        """Test template with no variables."""
        template_path = tmp_path / "test.template"
        content = "Static content"
        template_path.write_text(content)

        result = render_template(str(template_path), {})
        assert result == content


class TestGeneratePackageJson:
    """Tests for generate_package_json function."""

    def test_creates_package_json(self, tmp_path):
        """Test that package.json is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_package_json("test-app", project_path)

        assert Path(result).exists()
        assert Path(result).name == "package.json"

    def test_contains_project_name(self, tmp_path):
        """Test that package.json contains the project name."""
        project_path = create_project_directory("my-cool-app", str(tmp_path))
        result = generate_package_json("my-cool-app", project_path)

        content = Path(result).read_text()
        assert "my-cool-app" in content


class TestCopyStaticConfigFiles:
    """Tests for copy_static_config_files function."""

    def test_copies_config_files(self, tmp_path):
        """Test that config files are copied."""
        project_path = create_project_directory("test-app", str(tmp_path))
        created_files = copy_static_config_files(project_path)

        # Check that files were created
        assert len(created_files) > 0

        # Check specific config files
        project_dir = Path(project_path)
        expected_files = [
            "vite.config.ts",
            "tsconfig.json",
            "tsconfig.node.json",
            "tailwind.config.js",
            "postcss.config.js",
            ".gitignore",
        ]

        for file_name in expected_files:
            file_path = project_dir / file_name
            if file_path.exists():  # Only check if template exists
                assert str(file_path) in created_files


class TestGenerateIndexHtml:
    """Tests for generate_index_html function."""

    def test_creates_index_html(self, tmp_path):
        """Test that index.html is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_index_html("test-app", project_path)

        assert Path(result).exists()
        assert Path(result).name == "index.html"

    def test_contains_project_name(self, tmp_path):
        """Test that index.html contains the project name in title."""
        project_path = create_project_directory("my-app", str(tmp_path))
        result = generate_index_html("my-app", project_path)

        content = Path(result).read_text()
        assert "my-app" in content


class TestGenerateMainTsx:
    """Tests for generate_main_tsx function."""

    def test_creates_main_tsx(self, tmp_path):
        """Test that src/main.tsx is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_main_tsx(project_path)

        assert Path(result).exists()
        assert Path(result).name == "main.tsx"
        assert "src" in result


class TestGenerateIndexCss:
    """Tests for generate_index_css function."""

    def test_creates_index_css(self, tmp_path):
        """Test that src/index.css is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_index_css(project_path)

        assert Path(result).exists()
        assert Path(result).name == "index.css"
        assert "src" in result

    def test_contains_tailwind_directives(self, tmp_path):
        """Test that index.css contains Tailwind directives."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_index_css(project_path)

        content = Path(result).read_text()
        assert "@tailwind base" in content
        assert "@tailwind components" in content
        assert "@tailwind utilities" in content


class TestGenerateAppTsx:
    """Tests for generate_app_tsx function."""

    def test_creates_app_tsx(self, tmp_path):
        """Test that src/App.tsx is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        routes = [
            {"path": "/", "component": "HomePage"},
            {"path": "/about", "component": "AboutPage"},
        ]
        result = generate_app_tsx(routes, project_path)

        assert Path(result).exists()
        assert Path(result).name == "App.tsx"

    def test_contains_routes(self, tmp_path):
        """Test that App.tsx contains all routes."""
        project_path = create_project_directory("test-app", str(tmp_path))
        routes = [
            {"path": "/", "component": "HomePage"},
            {"path": "/dashboard", "component": "DashboardPage"},
        ]
        result = generate_app_tsx(routes, project_path)

        content = Path(result).read_text()
        assert 'path="/"' in content
        assert 'path="/dashboard"' in content
        assert "HomePage" in content
        assert "DashboardPage" in content

    def test_contains_imports(self, tmp_path):
        """Test that App.tsx contains component imports."""
        project_path = create_project_directory("test-app", str(tmp_path))
        routes = [{"path": "/", "component": "HomePage"}]
        result = generate_app_tsx(routes, project_path)

        content = Path(result).read_text()
        assert "import HomePage from './pages/HomePage'" in content


class TestGenerateComponent:
    """Tests for generate_component function."""

    def test_creates_component_file(self, tmp_path):
        """Test that component file is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_component(
            component_name="Button",
            component_type="atom",
            props=None,
            classes="px-4 py-2 bg-blue-500",
            project_path=project_path,
        )

        assert Path(result).exists()
        assert Path(result).name == "Button.tsx"
        assert "components" in result

    def test_component_without_props(self, tmp_path):
        """Test component generation without props."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_component(
            component_name="Spinner",
            component_type="atom",
            props=None,
            classes="animate-spin",
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "const Spinner: React.FC = ()" in content
        assert "interface" not in content

    def test_component_with_props(self, tmp_path):
        """Test component generation with props."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_component(
            component_name="Button",
            component_type="atom",
            props={"label": "string", "onClick": "() => void"},
            classes="px-4 py-2",
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "interface ButtonProps" in content
        assert "label: string" in content
        assert "onClick: () => void" in content

    def test_component_contains_classes(self, tmp_path):
        """Test that component contains specified CSS classes."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_component(
            component_name="Card",
            component_type="organism",
            props=None,
            classes="rounded-lg shadow-md p-6",
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "rounded-lg shadow-md p-6" in content


class TestGeneratePage:
    """Tests for generate_page function."""

    def test_creates_page_file(self, tmp_path):
        """Test that page file is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_page(
            page_name="HomePage",
            components=["Header", "Hero"],
            project_path=project_path,
        )

        assert Path(result).exists()
        assert Path(result).name == "HomePage.tsx"
        assert "pages" in result

    def test_page_with_custom_classes(self, tmp_path):
        """Test page generation with custom container classes."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_page(
            page_name="CustomPage",
            components=[],
            project_path=project_path,
            container_classes="max-w-4xl mx-auto flex flex-col",
        )

        content = Path(result).read_text()
        assert "max-w-4xl mx-auto flex flex-col" in content


    def test_page_with_components(self, tmp_path):
        """Test page generation with component imports."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_page(
            page_name="DashboardPage",
            components=["Sidebar", "MainContent", "Footer"],
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "import Sidebar from '../components/Sidebar'" in content
        assert "import MainContent from '../components/MainContent'" in content
        assert "<Sidebar />" in content
        assert "<MainContent />" in content

    def test_page_without_components(self, tmp_path):
        """Test page generation without components."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_page(
            page_name="AboutPage",
            components=[],
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "const AboutPage: React.FC" in content
        assert "{/* Page content */}" in content


class TestGenerateLayout:
    """Tests for generate_layout function."""

    def test_creates_layout_file(self, tmp_path):
        """Test that layout file is created."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_layout(
            layout_name="MainLayout",
            project_path=project_path,
            layout_type="main",
        )

        assert Path(result).exists()
        assert Path(result).name == "MainLayout.tsx"
        assert "layouts" in result

    def test_layout_contains_outlet(self, tmp_path):
        """Test that layout contains Outlet component."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_layout(
            layout_name="MainLayout",
            project_path=project_path,
        )

        content = Path(result).read_text()
        assert "import { Outlet } from 'react-router-dom'" in content
        assert "<Outlet />" in content

    def test_layout_fallback_logic(self, tmp_path):
        """Test layout generation when template does not exist (fallback)."""
        project_path = create_project_directory("test-app", str(tmp_path))
        # Use a name that definitely doesn't have a template
        result = generate_layout(
            layout_name="NonExistentLayout",
            project_path=project_path,
        )

        assert Path(result).exists()
        content = Path(result).read_text()
        assert "const NonExistentLayout: React.FC" in content
        assert "bg-gray-50" in content  # Default layout_type is 'main'

    def test_layout_auth_type_fallback(self, tmp_path):
        """Test layout fallback logic for auth type."""
        project_path = create_project_directory("test-app", str(tmp_path))
        result = generate_layout(
            layout_name="AuthFallbackLayout",
            project_path=project_path,
            layout_type="auth",
        )

        content = Path(result).read_text()
        assert "bg-gradient-to-br from-blue-50 to-indigo-100" in content



class TestScaffoldViteProject:
    """Tests for scaffold_vite_project function."""

    def test_creates_complete_project(self, tmp_path):
        """Test that complete project structure is created."""
        # Change to temp directory for this test
        original_dir = Path.cwd()
        try:
            # Create output directory in tmp_path
            output_dir = tmp_path / "output"
            output_dir.mkdir()

            routes = [
                {"path": "/", "component": "HomePage"},
                {"path": "/about", "component": "AboutPage"},
            ]

            # Mock the output directory
            import os
            old_cwd = os.getcwd()
            os.chdir(tmp_path)

            result = scaffold_vite_project("test-app", routes)

            os.chdir(old_cwd)

            # Check result structure
            assert "project_path" in result
            assert "generated_files" in result
            assert len(result["generated_files"]) > 0

            # Check that project directory exists
            assert Path(result["project_path"]).exists()

        finally:
            # Restore original directory
            pass

    def test_generated_files_list(self, tmp_path):
        """Test that generated files list is populated."""
        output_dir = tmp_path / "output"
        output_dir.mkdir()

        routes = [{"path": "/", "component": "HomePage"}]

        import os
        old_cwd = os.getcwd()
        os.chdir(tmp_path)

        result = scaffold_vite_project("test-app", routes)

        os.chdir(old_cwd)

        # Should have multiple files
        assert len(result["generated_files"]) >= 5

        # Check for expected files
        file_names = [Path(f).name for f in result["generated_files"]]
        assert "package.json" in file_names
        assert "index.html" in file_names
        assert "App.tsx" in file_names
