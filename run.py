import uvicorn
from config.logging import logger

if __name__ == "__main__":
    logger.info("Starting AI Review Analyzer...")
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)