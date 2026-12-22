from paths import TOKEN_PATH, CREDENTIALS_PATH
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]


def connect_gmail():
    creds = None
    token_file = TOKEN_PATH

    if token_file.exists():
        creds = Credentials.from_authorized_user_file(
            str(token_file), SCOPES
        )

    if not creds or not creds.valid:

        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                str(CREDENTIALS_PATH),
                SCOPES,
                autogenerate_code_verifier=True
            )
            creds = flow.run_local_server(port=0)

        token_file.write_text(creds.to_json())

    return build("gmail", "v1", credentials=creds)