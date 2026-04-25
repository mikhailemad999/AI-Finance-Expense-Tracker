"""
Transaction Classifier
Uses TF-IDF + Logistic Regression to auto-categorize transactions
based on their description text.
"""
import joblib
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression


class TransactionClassifier:
    def __init__(self):
        self.pipeline = Pipeline([
            ('tfidf', TfidfVectorizer(
                ngram_range=(1, 2),
                max_features=5000,
                stop_words='english',
                sublinear_tf=True,
            )),
            ('clf', LogisticRegression(
                max_iter=1000,
                C=1.0,
                solver='lbfgs',
            ))
        ])

    def train(self, descriptions: list[str], labels: list[str]):
        """Train classifier on description → category pairs."""
        self.pipeline.fit(descriptions, labels)

    def predict(self, description: str) -> tuple[str, float]:
        """Predict category and confidence score for a single description."""
        proba = self.pipeline.predict_proba([description])[0]
        label = self.pipeline.classes_[proba.argmax()]
        confidence = round(float(proba.max()), 3)
        return label, confidence

    def predict_batch(self, descriptions: list[str]) -> list[tuple[str, float]]:
        """Predict categories for multiple descriptions."""
        probas = self.pipeline.predict_proba(descriptions)
        results = []
        for proba in probas:
            label = self.pipeline.classes_[proba.argmax()]
            confidence = round(float(proba.max()), 3)
            results.append((label, confidence))
        return results

    def save(self, path: str):
        """Persist trained model to disk."""
        joblib.dump(self.pipeline, path)

    def load(self, path: str):
        """Load trained model from disk."""
        self.pipeline = joblib.load(path)
