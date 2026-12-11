from sqlalchemy import create_engine

from src.config import get_settings

settings = get_settings()

engine = create_engine(settings.database_url, echo=settings.debug)