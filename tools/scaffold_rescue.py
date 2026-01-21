import os
from pathlib import Path

# Config
TEMPLATE_DIR = Path("templates/vite")
TARGET_DIR = Path("output/Antigravity Application")
PROJECT_NAME = "antigravity-application"

# Mappings (Template Name -> Target Name)
FILES = {
    "package.json.template": "package.json",
    "vite.config.ts.template": "vite.config.ts",
    "index.html.template": "index.html",
    "tsconfig.json.template": "tsconfig.json",
    "tsconfig.node.json.template": "tsconfig.node.json",
    "tailwind.config.js.template": "tailwind.config.js",
    "postcss.config.js.template": "postcss.config.js",
    ".gitignore.template": ".gitignore",
    "main.tsx.template": "src/main.tsx",
    "App.tsx.template": "src/App.tsx",
    "index.css.template": "src/index.css"
}

def rescue():
    if not TARGET_DIR.exists():
        print(f"Starting legacy creation of {TARGET_DIR}")
        TARGET_DIR.mkdir(parents=True, exist_ok=True)
    
    # Ensure src exists for main.tsx etc
    (TARGET_DIR / "src").mkdir(exist_ok=True)

    for temp_name, target_name in FILES.items():
        src = TEMPLATE_DIR / temp_name
        dst = TARGET_DIR / target_name
        
        if not src.exists():
            print(f"Skipping missing template: {src}")
            continue

        content = src.read_text()
        content = content.replace("{{project_name}}", PROJECT_NAME)
        
        dst.write_text(content)
        print(f"Restored: {target_name}")

if __name__ == "__main__":
    rescue()
