"""Raccord entre l'API et le mod?le entra?n?, configurable par MODEL_PATH."""
import os
from pathlib import Path

from api.schemas import ApiLabel, ApiPrediction
from sentiment_app import predict as prediction_module
from sentiment_app.predict import ModelLabel

MODEL_PATH = Path(os.getenv("MODEL_PATH", str(prediction_module.MODELE)))
SEUIL_ABSTENTION = 0.60
ETIQUETTES: dict[ModelLabel, ApiLabel] = {"negative": "NEGATIVE", "positive": "POSITIVE"}

class SentimentClassifier:
    """Enveloppe du mod?le TP2 avec le contrat de l'API."""
    model_name = "tfidf-logreg (TP2, mod?le configurable)"

    def __init__(self) -> None:
        prediction_module.MODELE = MODEL_PATH
        prediction_module.charger_modele.cache_clear()
        pipeline = prediction_module.charger_modele()
        if set(pipeline.classes_) != set(ETIQUETTES):
            raise ValueError("classes du mod?le incompatibles : negative et positive attendues")

    def predict(self, text: str) -> ApiPrediction:
        r = prediction_module.predict(text)
        label: ApiLabel = "INDETERMINE" if r["score"] < SEUIL_ABSTENTION else ETIQUETTES[r["label"]]
        return {"label": label, "score": r["score"], "text": text[:100]}

def load_model() -> SentimentClassifier:
    return SentimentClassifier()
