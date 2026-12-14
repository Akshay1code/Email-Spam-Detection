# MailGuard frontend
React + Vite interface for the spam classifier.

## Run
`npm install` then `npm run dev`.
Copy `.env.example` to `.env` if the Flask URL differs from localhost:5000.

## Backend contract
POST /predict with JSON `{ "email": "message text" }`.
Expected JSON: `{ "success": true, "prediction": 1, "label": "spam" }` (0/ham for legitimate messages). Enable CORS for the Vite origin in Flask.

Gmail connection and inbox are UI placeholders only. OAuth and fetching are not implemented. Session statistics count successful predictions in memory and reset on refresh. The offline benchmark is from the supplied SMS test results, not Gmail data. No message bodies are stored in the frontend history.
