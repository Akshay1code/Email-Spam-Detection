import os
import re
from dotenv import load_dotenv
from imapclient import IMAPClient
import pyzmail
from bs4 import BeautifulSoup

load_dotenv()

HOST = "imap.gmail.com"
USERNAME = os.environ["EMAIL_USER"]
PASSWORD = os.environ["EMAIL_PASS"]


def fetch_emails(limit=100):

    emails = []

    with IMAPClient(HOST, ssl=True) as server:

        server.login(USERNAME, PASSWORD)
        server.select_folder("INBOX", readonly=True)

        messages = server.search(["ALL"])

        if not messages or limit <= 0:
            return []

        latest_ids = sorted(messages, reverse=True)[:limit]

        raw_content = server.fetch(
            latest_ids,
            ["BODY.PEEK[]", "INTERNALDATE", "X-GM-MSGID"]
        )

        for mail_id in latest_ids:

            mail_data = raw_content[mail_id]

            message = pyzmail.PyzMessage.factory(
                mail_data[b"BODY[]"]
            )

            subject = message.get_subject()
            sender = message.get_addresses("from")
            reply_to = message.get_addresses("reply-to")

            sender_address = sender[0][1] if sender else ""
            reply_to_address = reply_to[0][1] if reply_to else ""

            sender_domain = (
                sender_address.rsplit("@", 1)[-1].lower()
                if "@" in sender_address else ""
            )

            received_date = mail_data.get(b"INTERNALDATE")
            gmail_id = mail_data.get(b"X-GM-MSGID")

            # Email authentication headers
            authentication = message.get(
                "Authentication-Results", ""
            )

            # Extract authentication results
            auth_results = {}

            for protocol in ["spf", "dkim", "dmarc"]:

                match = re.search(
                    rf"\b{protocol}\s*=\s*([a-z]+)",
                    str(authentication),
                    re.IGNORECASE
                )

                auth_results[protocol] = (
                    match.group(1).lower()
                    if match else "unknown"
                )

            # Extract email body
            body = ""
            html_body = ""

            if message.text_part:
                body = message.text_part.get_payload().decode(
                    message.text_part.charset or "utf-8",
                    errors="replace"
                )

            if message.html_part:
                html_body = message.html_part.get_payload().decode(
                    message.html_part.charset or "utf-8",
                    errors="replace"
                )

            # Extract links from HTML
            urls = set()

            if html_body:
                soup = BeautifulSoup(html_body, "html.parser")

                for link in soup.find_all("a", href=True):
                    href = link["href"]

                    if href.lower().startswith(("http://", "https://")):
                        urls.add(href)

                if not body:
                    body = soup.get_text(" ", strip=True)

            # Extract URLs from plain text
            urls.update(
                re.findall(r'https?://[^\s<>"\']+', body)
            )

            # Count attachments
            attachments = [
                part.filename
                for part in message.mailparts
                if part.filename and not part.is_body
            ]

            # Final email object
            emails.append({
                "id": mail_id,
                "gmail_id": str(gmail_id) if gmail_id is not None else None,
                "sender": sender_address,
                "sender_domain": sender_domain,
                "reply_to": reply_to_address,
                "subject": subject or "",
                "body": body,

                "received_at": (
                    received_date.isoformat()
                    if received_date else None
                ),

                "authentication": str(authentication),

                "spf": auth_results["spf"],
                "dkim": auth_results["dkim"],
                "dmarc": auth_results["dmarc"],

                "urls": list(urls),
                "url_count": len(urls),

                "attachments": attachments,
                "attachment_count": len(attachments)
            })

    return emails


if __name__ == "__main__":

    emails = fetch_emails(5)

    for email in emails:

        for key, value in email.items():
            print(f"{key}: {value}")

        print("-" * 60)
