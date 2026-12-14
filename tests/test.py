import pytest
from app.shared import config
from fastapi.testclient import TestClient
from app.main import application
from app.api.urls import Url
import tests.test_data as test_data

version = config.VERSION.split(".")[0]
url_prefix = f"/api/v{version}"

client = TestClient(application)


def test_prediction_valid_input():
    payload = {"subject": test_data.TEST_VALID_EMAIL_SUBJECTS}
    print(url_prefix + Url.CLASSIFY)
    response = client.post(url=url_prefix + Url.CLASSIFY, json=payload)
    assert response.status_code == 200
    assert "category" in response.json()


def test_prediction_junk_input():
    payload = {"subject": test_data.TEST_JUNK_EMAIL_SUBJECTS}
    response = client.post(url=url_prefix + Url.CLASSIFY, json=payload)
    assert response.status_code == 200
    assert "category" in response.json()
    assert response.json()["category"] == config.JUNK


def test_prediction_invalid_input():
    payload = {"subject": test_data.TEST_INVALID_EMAIL_SUBJECTS}
    response = client.post(url=url_prefix + Url.CLASSIFY, json=payload)
    assert response.status_code == 200
    assert "category" in response.json()
    assert response.json()["category"] == config.JUNK


def test_prediction_missing_subject():
    payload = {}
    response = client.post(url=url_prefix + Url.CLASSIFY, json=payload)
    assert response.status_code == 500


def test_logs_fetch():
    response = client.get(url_prefix + Url.LOGS)
    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    assert "logs" in response.json()


def test_metrics_endpoint():
    response = client.get(url_prefix + Url.METRICS)
    assert response.status_code == 200
    assert isinstance(response.json(), dict)
    assert "accuracy" in response.json()


