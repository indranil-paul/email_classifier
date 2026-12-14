from app.shared import config
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.orm import declarative_base


Base = declarative_base()


class PredictionLog(Base):
    """ SQLAlchemy ORM model for logging predictions to SQLite database. """
    __tablename__: str = config.TABLE_NAME

    id = Column(Integer, primary_key=True, index=True)
    email_text = Column(String)
    predicted_category = Column(String)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))
