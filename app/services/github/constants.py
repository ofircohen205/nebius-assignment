IGNORE_DIRS = {
    ".git", "node_modules", "dist", "build", ".venv", "venv", "__pycache__", 
    "target", ".next", ".nuxt", ".docusaurus", "vendor", "bower_components",
    "bin", "obj", ".vscode", ".idea", "coverage", ".nyc_output", ".pytest_cache"
}

IGNORE_EXTS = {
    ".png", ".jpg", ".jpeg", ".gif", ".ico", ".pdf", ".zip", ".tar", ".gz", 
    ".lock", ".pyc", ".svg", ".woff", ".woff2", ".ttf", ".eot", ".mp4", 
    ".webm", ".ogv", ".mov", ".wav", ".mp3", ".iso", ".dmg", ".exe", ".map"
}

PRIORITY_FILES = {
    "README.md": 100,
    "README.rst": 100,
    "pyproject.toml": 95,
    "package.json": 95,
    "requirements.txt": 90,
    "Cargo.toml": 95,
    "go.mod": 95,
    "composer.json": 95,
    "docker-compose.yml": 85,
    "compose.yaml": 85,
    "Dockerfile": 85,
    "Makefile": 80,
    "main.py": 75,
    "app.py": 75,
    "index.js": 75,
    "index.ts": 75,
    "server.js": 75,
    "main.go": 75,
    "index.html": 70,
    ".env.example": 60,
    "manage.py": 65,
}
