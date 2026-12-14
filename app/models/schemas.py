from app.shared import config
from pydantic import BaseModel, Field


class Email(BaseModel):
    """ Pydantic model for email prediction request. """
    subject: str = Field(default="", min_length=5, max_length=500, description="The subject line of the email.")


class EmailResponse(BaseModel):
    """ Pydantic response model """
    category: str = Field(default=config.UNCATEGORIZED, description="Predicted category of the email.")
