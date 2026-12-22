from auth import connect_gmail
from reader import get_emails
from extractor import extract_deadline
from db import initialize_db, is_processed, save_result
from db import get_deadlines

initialize_db()

service = connect_gmail()
emails = get_emails(service, limit=5)

for email in emails:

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

    save_result(email["id"], result)

    if result["has_deadline"]:
        print(result)

print("\nSaved Deadlines:")

for title, description, date, time in get_deadlines():
    print("Title:", title)
    print("Description:", description)
    print("Due:", date, time)
    print("--------------------")