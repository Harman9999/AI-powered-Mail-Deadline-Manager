import base64
from email import policy
from email.parser import BytesParser
from bs4 import BeautifulSoup


def get_emails(service, limit=10, should_stop=lambda: False):
    response = service.users().messages().list(
        userId="me",
        labelIds=["INBOX"],
        q="category:primary",
        maxResults=limit
    ).execute()

    emails = []

    for message in response.get("messages", []):
        if should_stop():
            break
        raw_email = service.users().messages().get(
            userId="me",
            id=message["id"],
            format="raw"
        ).execute()

        decoded = base64.urlsafe_b64decode(raw_email["raw"])

        parsed = BytesParser(policy=policy.default).parsebytes(decoded)

        body = parsed.get_body(preferencelist=("plain", "html"))
        content = body.get_content() if body else ""

        if body and body.get_content_type() == "text/html":
            content = BeautifulSoup(content, "html.parser").get_text(
                separator=" ", strip=True
            )

        emails.append({
            "id": message["id"],
            "subject": str(parsed.get("Subject", "")),
            "sender": str(parsed.get("From", "")),
            "date": str(parsed.get("Date", "")),
            "body": content
        })

    return emails