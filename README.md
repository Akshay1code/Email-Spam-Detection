# MailGuard

MailGuard is a full-stack email spam detection workspace. It connects to a Gmail inbox in read-only mode, classifies messages with two selectable machine-learning models, and presents the results in a responsive React interface.

## Highlights

- DistilBERT classification using `adevferjani/distilbert-spam-ceas08`.
- Existing TF-IDF + Multinomial Naive Bayes classifier retained as a second model.
- Model selector for comparing DistilBERT and Naive Bayes predictions.
- Gmail IMAP integration with SPF, DKIM, DMARC, reply-to, URL, and attachment metadata extraction.
- Read-only live Gmail updates through a WebSocket backed by IMAP IDLE.
- Responsive React/Vite frontend with inbox search, filters, scores, and model comparison.
- Credentials loaded from environment variables and excluded from version control.

## Architecture

```text
Gmail / IMAP (read-only)
          │
          ▼
backend/server/reader.py ── email text + metadata
          │
          ▼
backend/server/model_service.py
       ┌──┴──────────────┐
       ▼                 ▼
 DistilBERT       Naive Bayes baseline
       └──┬──────────────┘
          ▼
       Flask REST API ───────────────► React + Vite frontend
          │                                  │
          └── WebSocket + IMAP IDLE ◄────────┘
```

### Backend

- `server/app.py` exposes the HTTP API and initializes the model service.
- `server/model_service.py` loads both models once and supports batch inference.
- `server/reader.py` fetches Gmail messages and extracts safe metadata.
- `server/live_server.py` provides the live Gmail WebSocket stream.
- `models/` contains the existing Naive Bayes and TF-IDF pickle artifacts.

### Frontend

- React pages provide the dashboard, classifier, Gmail inbox, and settings views.
- The selected model controls manual predictions and Gmail classifications.
- The bottom-center Quick Actions menu provides radial page navigation.
- The Gmail WebSocket is opened only while the Gmail Inbox page is active.

## API reference

### `POST /predict`

Classifies manually supplied text using the selected model.

Request:

```json
{
  "email": "Your message text",
  "model": "distilbert"
}
```

`model` can be `distilbert` or `naive_bayes`.

Response fields include:

```json
{
  "success": true,
  "model": "distilbert",
  "prediction": 0,
  "label": "ham",
  "spam_score": 0.02,
  "ham_score": 0.98,
  "distilbert_label": "ham",
  "naive_bayes_label": "ham"
}
```

`prediction` is `0` for ham and `1` for spam.

### `GET /emails?model=distilbert`

Fetches and classifies the latest Gmail messages. The endpoint accepts the same model values as `/predict` and returns message content, selected-model output, and extracted metadata.

### WebSocket `ws://127.0.0.1:8765?model=distilbert`

The WebSocket is used only by the Gmail Inbox page. The backend keeps an IMAP IDLE connection open and waits for Gmail mailbox notifications instead of polling on a fixed interval. When a new message is reported, it is fetched, classified, and sent to the browser as:

```json
{
  "type": "emails",
  "model": "distilbert",
  "emails": []
}
```

## Setup

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows
.venv\\Scripts\\activate
# macOS/Linux
# source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env
```

Edit `backend/.env`:

```env
EMAIL_USER=your-gmail-address@example.com
EMAIL_PASS=your-gmail-app-password
```

Use a Gmail App Password when two-step verification is enabled. Never commit `.env` or real credentials.

Start the backend from the `backend` directory:

```bash
cd backend
python -m server.app
```

The Flask API listens on `http://localhost:5000`; the live WebSocket listens on `ws://127.0.0.1:8765`.

### 2. Frontend

```bash
cd frontend
npm install
copy .env.example .env
npm run dev
```

The frontend defaults to `http://localhost:5000`. Set `VITE_API_URL` in `frontend/.env` if the backend runs elsewhere. Set `VITE_WS_URL` if the WebSocket is not at `ws://127.0.0.1:8765`.

## Security and privacy

- Gmail access uses IMAP read-only mode.
- Email URLs are extracted as metadata but never opened or visited by the application.
- Credentials belong only in local `.env` files.
- Authentication headers are treated as signals, not proof that a message is legitimate.
- Model confidence is informational; users should review suspicious messages.
- The project does not claim improved accuracy without evaluation on labelled real-world email data.

## Development checks

```bash
python -m py_compile backend/server/*.py
cd frontend
npm run build
```

## License

Add the project license that matches your intended use before publishing to GitHub.
