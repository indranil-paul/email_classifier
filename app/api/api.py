import json
import os
import app.db.database as db
from app.shared import log
from app.shared import config, utils
from sqlalchemy.orm import Session
from app.services.email_classifier import EmailClassifier
from fastapi import Depends, APIRouter, HTTPException, status
from fastapi.responses import JSONResponse
from app.models.schemas import Email, EmailResponse
from app.api.urls import Url

router = APIRouter()

# ======================[ API Endpoints ]======================


@router.post(Url.CLASSIFY,
             response_model=EmailResponse,
             tags=["Email Classification"],
             summary="Classify Email")
async def classify_emails(email: Email, database: Session = Depends(db.get_database)):
    """
    Predict the category of an email using a pre-trained model.
    Payload: { "subject": "Customer creation request" }
    Response: { "category": "Account Creation" }
    """
    try:
        log.info("Received prediction request.")

        if not email or not email.subject:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email subject is required.")

        if utils.is_junk_email(subject=email.subject):
            log.warning("Email classified as junk.")
            return JSONResponse(content={"category": config.JUNK}, status_code=status.HTTP_200_OK)

        email_classifier = EmailClassifier(database=database)
        category = email_classifier.classify(email=email.subject)

        return JSONResponse(
            content={"category": category if category else config.UNCATEGORIZED},
            status_code=status.HTTP_200_OK
        )
    except Exception as e:
        log.error(f"Error during prediction: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail="Prediction failed.")


@router.get(Url.LOGS,
            response_model=dict,
            tags=["Email Classification"],
            summary="Fetch all logs from SQLite DB")
async def get_logs():
    """
    Fetch all logs from SQLite DB.
    Response: { "logs": [ { "id": 1, "email": "Customer creation request", "category": "Account Creation" }, ... ] }
    """
    try:
        log.info("Fetching logs from SQLite DB.")
        rows = utils.get_prediction_logs()
        return JSONResponse(content={"logs": rows}, status_code=status.HTTP_200_OK)
    except Exception as e:
        log.error(f"Error fetching logs: {e}")
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Error fetching logs: {e}")


@router.get(Url.METRICS,
            response_model=dict,
            tags=["Email Classification"],
            summary="Get model evaluation metrics")
def get_metrics():
    try:
        if not os.path.exists(config.METRICS_PATH):
            raise HTTPException(status_code=404, detail="Metrics not found. Train the model first.")

        with open(config.METRICS_PATH, "r") as f:
            metrics = json.load(f)
        return JSONResponse(content=metrics, status_code=status.HTTP_200_OK)

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading metrics: {str(e)}")

# ======================[ End of API Endpoints ]======================
