from auth import connect_gmail
from reader import get_emails
from extractor import extract_deadline
from db import initialize_db, is_processed, save_result


def scan_emails(should_stop=lambda: False):
    initialize_db()

    service = connect_gmail()
    emails = get_emails(
        service,
        limit=80,
        should_stop=should_stop
    )

    for email in emails:

        if should_stop():
            print("Scan cancelled.")
            return
        
        if is_processed(email["id"]):
            print("Skipping processed email")
            continue

        email_text = f"""
        Subject: {email['subject']}
        Sender: {email['sender']}
        Date: {email['date']}
        Body: {email['body']}
        """

        result = extract_deadline(email_text)

        if not isinstance(result, dict):
            print("Invalid AI response")
            continue

        if not isinstance(result.get("has_deadline"), bool):
            print("Missing or invalid has_deadline field")
            continue

        save_result(email["id"], result)

        if result["has_deadline"]:
            print(result)


if __name__ == "__main__":
    scan_emails()