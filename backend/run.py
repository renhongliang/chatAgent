"""Uvicorn server startup script"""

import uvicorn

from src.api.main import app
from src.lib.config import settings

if __name__ == "__main__":
    import logging
    
    # Suppress watchfiles INFO logs
    logging.getLogger("watchfiles.main").setLevel(logging.WARNING)
    
    uvicorn.run(
        "src.api.main:app",
        host=settings.host,
        port=settings.port,
        reload=True,  # Enable auto-reload in development
        log_level=settings.log_level.lower(),
        # Exclude directories from file watching to reduce noise
        reload_excludes=[
            "*.pyc",
            "*.pyo",
            "*.pyd",
            "__pycache__",
            "*.log",
            "logs/*",
            "data/*",
            "venv/*",
            ".git/*",
            "*.db",
            "*.sqlite",
            "*.sqlite3",
        ],
        # Only watch source code directory
        reload_dirs=["src"],
    )

