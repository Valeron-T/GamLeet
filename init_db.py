import logging

logger = logging.getLogger(__name__)

from database import engine, Base
import models

def init_db():
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables initialized.")

if __name__ == "__main__":
    init_db()
