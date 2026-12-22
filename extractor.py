import ollama
import json

def extract_deadline(email):
    response = ollama.chat(
        model="llama3.2",
        messages=[
            {
                "role": "system",
                "content": """
                You extract deadlines from emails.

                Return a JSON object containing:
                - has_deadline: true or false
                - title: A short, descriptive name of the task
                - description: A clear explanation of what the user
                needs to complete or submit
                - due_date: YYYY-MM-DD or null
                - due_time: HH:MM or null

                Rules:
                - Avoid generic titles such as "Assignment 1" but you can include them like "Assignment 1: ...".
                - Include the purpose of the assignment in the title.
                - The description must explain the actual task.
                - Do not invent requirements not mentioned in the email.
                - If there is no deadline, return null for the other fields.
                - Always include every required JSON field.
                - Exclude login verification codes and security alerts.
                - Exclude promotional emails and advertisements.
                - Distinguish event start dates from actual deadlines.
                - Only extract deadlines that require meaningful user action.
                - Do not invent missing dates or times.
                """
            },
            {
                "role": "user",
                "content": email
            }
        ],
        format="json",
        options={"temperature": 0}
    )

    return json.loads(response.message.content)