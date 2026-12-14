from flask import *
from flask_cors import CORS
from server.reader import fetch_emails
from server.model_service import ModelService
from server.live_server import start_live_server
import threading

EMAIL_FETCH_LIMIT = 100

app = Flask(__name__)
CORS(app)
model_service = ModelService()
live_started = False
live_lock = threading.Lock()

@app.before_request
def ensure_live_server():
    global live_started
    if not live_started:
        with live_lock:
            if not live_started:
                start_live_server(model_service)
                live_started = True

@app.post("/predict")
def predict():
    data = request.get_json()
    review = data.get("email")
    result = model_service.predict(review)
    selected = data.get("model", "distilbert").lower()
    if selected not in {"distilbert", "naive_bayes"}:
        return jsonify({"success": False, "message": "Unknown model selected."}), 400
    return jsonify({"success": True, "model": selected, **model_service.select(result, selected)})

@app.get("/emails")
def get_emails():
    selected = request.args.get("model", "distilbert").lower()
    if selected not in {"distilbert", "naive_bayes"}:
        return jsonify({"success": False, "message": "Unknown model selected."}), 400
    emails = fetch_emails(EMAIL_FETCH_LIMIT)
    predictions = model_service.predict_batch([
        email["subject"] + "\n" + email["body"] for email in emails
    ])
    for email, result in zip(emails, predictions):
        email.update(model_service.select(result, selected))
        email["model"] = selected
    return jsonify({"success": True, "emails": emails}), 200

if __name__ == "__main__":
    app.run(use_reloader=False, debug=True)
