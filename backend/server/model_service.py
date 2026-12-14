"""Loads and runs the two MailGuard classifiers once per Flask process."""
import re
import pickle
from pathlib import Path

from bs4 import BeautifulSoup

MODEL_NAME = "adevferjani/distilbert-spam-ceas08"


def preprocess(text):
    text = BeautifulSoup(text or "", "html.parser").get_text(" ").lower()
    text = re.sub(r"https?://\S+|www\.\S+", "urltoken", text)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.\w+", "emailtoken", text)
    return re.sub(r"\d+", "numtoken", text)


class ModelService:
    def __init__(self):
        model_dir = Path(__file__).resolve().parents[1] / "models"
        with (model_dir / "email_detection.pkl").open("rb") as handle:
            self.nb_model = pickle.load(handle)
        with (model_dir / "tv_vectoriser.pkl").open("rb") as handle:
            self.vectorizer = pickle.load(handle)

        self.bert = None
        self.device = "cpu"
        try:
            import torch
            from transformers import pipeline
            device = 0 if torch.cuda.is_available() else -1
            self.device = "cuda" if device == 0 else "cpu"
            self.bert = pipeline("text-classification", model=MODEL_NAME, device=device)
        except Exception as error:
            # NB remains available if the optional Hugging Face stack is absent.
            self.bert_error = str(error)

    @staticmethod
    def _bert_scores(output):
        scores = {"spam": 0.0, "ham": 0.0}
        for item in output:
            label = str(item["label"]).lower()
            if "spam" in label or label in ("label_1", "1"):
                scores["spam"] = float(item["score"])
            elif "ham" in label or label in ("label_0", "0"):
                scores["ham"] = float(item["score"])
        total = scores["spam"] + scores["ham"]
        return {key: value / total for key, value in scores.items()} if total else scores

    def predict_batch(self, texts):
        cleaned = [preprocess(text) for text in texts]
        vectors = self.vectorizer.transform(cleaned)
        nb_probabilities = self.nb_model.predict_proba(vectors)
        classes = list(self.nb_model.classes_)
        bert_outputs = []
        if self.bert:
            bert_outputs = self.bert(cleaned, truncation=True, max_length=256, top_k=None)
            if bert_outputs and isinstance(bert_outputs[0], dict):
                bert_outputs = [bert_outputs]

        results = []
        for index, row in enumerate(nb_probabilities):
            nb_spam = float(row[classes.index(1)])
            nb_ham = float(row[classes.index(0)])
            bert = self._bert_scores(bert_outputs[index]) if bert_outputs else {"spam": nb_spam, "ham": nb_ham}
            results.append({
                "spam_score": bert["spam"], "ham_score": bert["ham"],
                "label": "spam" if bert["spam"] >= bert["ham"] else "ham",
                "prediction": 1 if bert["spam"] >= bert["ham"] else 0,
                "naive_bayes_spam_score": nb_spam, "naive_bayes_ham_score": nb_ham,
                "naive_bayes_label": "spam" if nb_spam >= nb_ham else "ham",
                "naive_bayes_prediction": 1 if nb_spam >= nb_ham else 0,
            })
        return results

    def predict(self, text):
        return self.predict_batch([text])[0]

    @staticmethod
    def select(result, model):
        prefix = "naive_bayes_" if model == "naive_bayes" else ""
        return {
            "prediction": result[f"{prefix}prediction"],
            "label": result[f"{prefix}label"],
            "spam_score": result[f"{prefix}spam_score"],
            "ham_score": result[f"{prefix}ham_score"],
            "distilbert_label": result["label"],
            "naive_bayes_label": result["naive_bayes_label"],
        }
