import os
import json
import pickle
import pandas as pd
from sklearn.preprocessing import LabelEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report
from sklearn.model_selection import train_test_split
from sentence_transformers import SentenceTransformer
from joblib import dump
from app.shared import log, config
from email_preparator import EmailPreparatorFactory


class EmailClassifierTrainer:
    """
    Trains a multilingual email classifier using LaBSE embeddings + Logistic Regression.
    Handles preprocessing, embedding, training, and evaluation.
    """
    def __init__(self, training_data_path=None, model_name=None):
        self.model_name = model_name if model_name else config.MODEL_NAME
        self.label_encoder = LabelEncoder()
        self.classifier = LogisticRegression(max_iter=1000)
        self.embedding_model = SentenceTransformer(self.model_name)
        self.training_data_path = training_data_path if training_data_path else os.path.join(config.DATA_DIR, config.EXTRACTED_CSV)
        self.X_train, self.X_test = None, None
        self.y_train, self.y_test = None, None
        log.info("EmailClassifierTrainer - Initialized")

    @staticmethod
    def extract_emails():
        """Extract the emails from the ZIP file and prepare the training dataset"""
        log.info("Extracting and preparing emails...")
        EmailPreparatorFactory().process_emails()

    def load_and_prepare_training_data(self):
        """Load and prepare the training data for the classifier"""
        df_training_data = pd.read_csv(self.training_data_path)
        df_training_data['label'] = self.label_encoder.fit_transform(df_training_data['category'])

        # Save the label encoder
        with open(config.PKL_NAME, "wb") as fp:
            pickle.dump(self.label_encoder, fp)
        log.info(f"Label encoder saved to {config.PKL_NAME}")

        # Generate sentence embeddings from email subjects using LaBSE
        subjects = df_training_data['subject'].tolist()
        category = df_training_data['label'].tolist()

        # Generate embeddings
        embeddings = self.embedding_model.encode(subjects, show_progress_bar=True)
        
        # Split the embeddings and labels into training and test sets
        self.X_train, self.X_test, self.y_train, self.y_test = train_test_split(
            embeddings, category, test_size=0.2, random_state=42
        )
        log.info(f"Training data split into {len(self.X_train)} training and {len(self.X_test)} test samples.")

    def train_model(self):
        """Train the classifier using the training data"""
        self.classifier.fit(self.X_train, self.y_train)

        # Save trained classifier
        dump(self.classifier, config.CLASSIFIER_MODEL_PATH)
        log.info(f"Classifier saved to {config.CLASSIFIER_MODEL_PATH}")

    def evaluate_model(self):
        """Generates and logs the evaluation metrics."""
        # Get all label indices (0 to n_classes - 1)
        all_labels = list(range(len(self.label_encoder.classes_)))
        predictions = self.classifier.predict(self.X_test)
        report = classification_report(
            self.y_test,
            predictions,
            labels=all_labels,
            target_names=self.label_encoder.classes_,
            output_dict=True,
            zero_division=0,
        )

        # Save metrics
        with open(config.METRICS_PATH, "w") as f:
            json.dump(report, f, indent=4)
        log.info(f"Metrics saved to {config.METRICS_PATH}")

    def run(self):
        self.extract_emails()
        self.load_and_prepare_training_data()
        self.train_model()
        self.evaluate_model()


if __name__ == "__main__":
    trainer = EmailClassifierTrainer()
    trainer.run()
    log.info("Training completed successfully.")
