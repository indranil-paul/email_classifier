"""
This file contains the configuration settings for the email classification project.
"""

# [ Project Settings ]
HOST = "0.0.0.0"
PORT = 8000
WORKERS = 1
VERSION = "1.0.0"
LOG_LEVEL = "INFO"
API_TITLE = "Email Classifier API"
API_DESCRIPTION = """
This API provides endpoints to classify email subjects into predefined categories using a multilingual model (LaBSE) and a traditional machine learning classifier.

### Features:
- **Classify Emails**: Submit email subjects and receive predicted categories.
- **View Metrics**: Access model performance metrics (precision, recall, F1, etc.).
- **Model Training**: Easily retrain the classification model on new data.
- **Prediction Logs**: Store classification logs in a SQLite database.

### Tech Stack:
- FastAPI
- scikit-learn
- SentenceTransformers (LaBSE)
- SQLite
- Pydantic
"""

# [ Paths & Filenames ]
DATA_DIR = "data"
DATABASE_URL = "sqlite:///./logs.db"
TABLE_NAME = "prediction_logs"
EXTRACTED_CSV = "extracted_emails.csv"
ZIPPED_FILE = "Email Examples.zip"
MAPPING_LIST_FILE = "email_categories.xlsx"
PKL_NAME = "output/category_encoder.pkl"
CLASSIFIER_MODEL_PATH = "output/email_classifier.joblib"
METRICS_PATH = "output/model_metrics.json"

# [ Constants ]
DATASET_COLS = ['category', 'file_name', 'subject', 'body']
UNCATEGORIZED = "Uncategorized"
JUNK = "Junk"
JUNK_SUBJECT_BODY_KEYWORDS = {"lottery", "investment", "bitcoin", "guaranteed", "win", "free", "offer", "congratulations", "click here", "urgent", "act now"}
SUSPICIOUS_DOMAINS = {"ru", "cn", "xyz", "club", "top", "tk", "ml"}
INVALID_ASCII_REGEX = r"[^\x20-\x7E\x09\x0A\x0D]"
MIN_SUBJECT_LENGTH = 5

# [ AL/ML ]
MODEL_NAME = "sentence-transformers/LaBSE"
