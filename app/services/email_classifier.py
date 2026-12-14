import os
import pickle
from joblib import load
from sqlalchemy.orm import Session
from sentence_transformers import SentenceTransformer
from app.shared import log, config
from app.models.models import PredictionLog
from app.shared import utils


class EmailClassifier(object):
    """
    Class to classify emails using a pre-trained Hugging Face model.
    """
    def __init__(self, database: Session):
        """
        Loads the tokenizer and model for email classification.
        """
        if not os.path.exists(config.CLASSIFIER_MODEL_PATH):
            raise FileNotFoundError(f"Model directory '{config.CLASSIFIER_MODEL_PATH}' does not exist.")

        if not os.path.exists(config.PKL_NAME):
            raise FileNotFoundError(f"Label encoder not found at {config.PKL_NAME}")

        self.database = database

        # Load SentenceTransformer model
        self.embedding_model = SentenceTransformer(config.MODEL_NAME)

        # Load classifier model
        self.classifier = load(config.CLASSIFIER_MODEL_PATH)

        # Load label encoder
        with open(config.PKL_NAME, "rb") as fp:
            self.label_encoder = pickle.load(fp)

        log.info("EmailClassifier - Initialized")

    def classify(self, email: str) -> str:
        """
        Predicts the category of the given email using LaBSE embeddings and a trained classifier.
        """
        log.debug(f"Classifying text: {email}")

        # Generate embedding
        embedding = self.embedding_model.encode([email])

        # Predict category
        prediction = self.classifier.predict(embedding)[0]
        predicted_category = self.label_encoder.inverse_transform([prediction])[0]

        # Log prediction
        prediction_log = PredictionLog(email_text=email, predicted_category=predicted_category)

        # Add log to SQLite DB and commit the transaction
        self.database.add(prediction_log)
        self.database.commit()

        log.info(f"Prediction logged: {predicted_category}")
        return predicted_category
