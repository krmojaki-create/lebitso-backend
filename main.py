import logging

from app.core.logging import configure_logging
from app.main import app


configure_logging()
logger = logging.getLogger(__name__)


if __name__ == "__main__":
    import uvicorn

    logger.info(
        "Starting Lebitso Backend API",
        extra={"host": "0.0.0.0", "port": 8080, "docs": "http://localhost:8080/docs"},
    )
    uvicorn.run(app, host="0.0.0.0", port=8080)
