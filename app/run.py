"""
@description: Entry point for the FastAPI application. This script sets up the FastAPI application and starts the server.
@usage: The server can be run with the command:
        python run.py
"""

import os
import uvicorn
import signal
from app.shared import handle_exit
from app.shared import log
from app.shared import config

# Signal handlers for graceful shutdown
signal.signal(signal.SIGINT, handle_exit)
signal.signal(signal.SIGTERM, handle_exit)

# Launch FastAPI app
if __name__ == "__main__":
    host = os.getenv("APP_HOST", config.HOST)
    port = int(os.getenv("APP_PORT", config.PORT))
    reload = os.getenv("APP_RELOAD", "false").lower() == "true"
    workers = int(os.getenv("APP_WORKERS", config.WORKERS))

    log.info(f"Starting server at http://{host}:{port}")

    uvicorn.run(
        "main:application",
        host=host,
        port=port,
        reload=reload,
        workers=workers,
        log_level=config.LOG_LEVEL.lower()
    )
