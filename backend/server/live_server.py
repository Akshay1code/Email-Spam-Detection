"""Read-only Gmail change stream over a local WebSocket."""
import asyncio
import json
import threading
import logging
from urllib.parse import parse_qs, urlparse

import os
from dotenv import load_dotenv
from imapclient import IMAPClient
from server.reader import fetch_emails, HOST

load_dotenv()
log = logging.getLogger(__name__)


def start_live_server(model_service, host="127.0.0.1", port=8765):
    async def handler(websocket):
        request_path = getattr(getattr(websocket, "request", None), "path", getattr(websocket, "path", ""))
        query = parse_qs(urlparse(request_path).query)
        model = query.get("model", ["distilbert"])[0]
        seen = set()
        try:
            initial = fetch_emails(100)
            seen.update(email["id"] for email in initial)
            if initial:
                predictions = model_service.predict_batch([email["subject"] + "\n" + email["body"] for email in initial])
                for email, prediction in zip(initial, predictions):
                    email.update(model_service.select(prediction, model))
                await websocket.send(json.dumps({"type": "emails", "model": model, "emails": initial}))

            with IMAPClient(HOST, ssl=True) as server:
                server.login(os.environ["EMAIL_USER"], os.environ["EMAIL_PASS"])
                server.select_folder("INBOX", readonly=True)
                server.idle()
                try:
                    while True:
                        changes = server.idle_check(timeout=60 * 60)
                        if not changes:
                            continue
                        server.idle_done()
                        emails = fetch_emails(100)
                        fresh = [email for email in emails if email["id"] not in seen]
                        seen.update(email["id"] for email in emails)
                        if fresh:
                            predictions = model_service.predict_batch([email["subject"] + "\n" + email["body"] for email in fresh])
                            for email, prediction in zip(fresh, predictions):
                                email.update(model_service.select(prediction, model))
                            await websocket.send(json.dumps({"type": "emails", "model": model, "emails": fresh}))
                        server.idle()
                finally:
                    server.idle_done()
        except Exception:
            log.exception("Gmail live WebSocket stopped")
            return

    async def run():
        from websockets.server import serve
        async with serve(handler, host, port):
            await asyncio.Future()

    def runner():
        try:
            asyncio.run(run())
        except Exception:
            log.exception("Could not start Gmail live WebSocket on %s:%s", host, port)

    thread = threading.Thread(target=runner, name="gmail-live-websocket", daemon=True)
    thread.start()
    return thread
