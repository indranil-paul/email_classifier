![Project Logo](assets/logo.png)

## Email Classifier
An ML-powered, REST API for **Email subject classification and categorization**, built with:

- 🔤 Multilingual support with [LaBSE](https://huggingface.co/sentence-transformers/LaBSE)
- 🧠 Classifier: Logistic Regression with LaBSE sentence embeddings
- ⚡ FastAPI backend with modular code structure
- 📊 Model metrics and logging via SQLite
- 📈 `/metrics` endpoint
- 🛡️ CORS & rate limiting support
- 🧠 Retrainable with CSV/ZIP datasets

### Architecture

#### Dataset:
- Load labeled email texts (CSV) with Pandas

#### Training:
- Logistic Regression with LaBSE sentence embeddings
- Save model & category encoder

#### API Prediction:
- FastAPI receives input text
- Tokenizes and feeds to the model
- Predicts email category
- Logs prediction to SQLite DB


### Steps To Run

1. Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2. Train the model:
    ```bash
    python -m email_classifier_trainer
    ```
3. Start the API server:
    ```bash
    python run.py
    ```
4. Send a POST request to the API using curl:
    ```bash
    curl -X POST "http://localhost:8000/classify" -H "Content-Type: application/json" -d '{"subject": "Your email subject here"}'
    ```
    Or use Swagger UI:
    ```bash
    http://localhost:8000/docs
    ```
### API Endpoints

- `POST /classify`: Classifies the email subject and returns the predicted category.
- `GET /logs`: Returns the logs of predictions made by the API.
- `GET /metrics`: Returns precision, recall, F1-score from the last training session.