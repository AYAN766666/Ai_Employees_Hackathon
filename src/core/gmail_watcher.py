"""
Gmail Watcher for the AI Employee system.
Monitors Gmail for new important messages and creates action files for Claude to process.
"""

import os
import pickle
import time
from datetime import datetime
from pathlib import Path
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv
from .base_watcher import BaseWatcher

# Load environment variables
load_dotenv()


class GmailWatcher(BaseWatcher):
    """
    Gmail Watcher implementation that monitors Gmail for new important messages.
    """
    SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

    def __init__(self, vault_path: str, credentials_path: str = None, check_interval: int = 120):
        super().__init__(vault_path, check_interval)
        self.credentials_path = credentials_path or os.getenv('GMAIL_CREDENTIALS_PATH', 'credentials.json')
        self.token_path = os.getenv('GMAIL_TOKEN_PATH', 'token.pickle')
        self.service = self._authenticate()
        self.processed_ids = set()
        self.load_processed_ids()

    def _authenticate(self):
        """
        Authenticate with Gmail API using OAuth2.
        """
        creds = None

        # Load existing token if available
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)

        # If there are no valid credentials, request authorization
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"Token refresh failed: {e}")
                    # Delete the old token file and start fresh
                    if os.path.exists(self.token_path):
                        os.remove(self.token_path)
                    creds = None

            if not creds:
                # Try to get credentials from environment variables first
                client_id = os.getenv('GMAIL_CLIENT_ID')
                client_secret = os.getenv('GMAIL_CLIENT_SECRET')
                redirect_uri = os.getenv('GMAIL_REDIRECT_URI', 'http://localhost:8080/callback')

                if client_id and client_secret:
                    # Create credentials from environment variables
                    from google.oauth2.credentials import Credentials
                    from google.auth.transport.requests import Request
                    import json

                    # Create a temporary credentials file
                    temp_creds = {
                        "installed": {
                            "client_id": client_id,
                            "client_secret": client_secret,
                            "redirect_uris": [redirect_uri],
                            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                            "token_uri": "https://oauth2.googleapis.com/token"
                        }
                    }

                    temp_creds_path = "temp_client_secret.json"
                    with open(temp_creds_path, 'w') as f:
                        json.dump(temp_creds, f)

                    # Use the InstalledAppFlow with the temporary file
                    flow = InstalledAppFlow.from_client_secrets_file(
                        temp_creds_path, self.SCOPES)
                    creds = flow.run_local_server(port=0)

                    # Clean up the temporary file
                    os.remove(temp_creds_path)

                    # Save the credentials for next run
                    with open(self.token_path, 'wb') as token:
                        pickle.dump(creds, token)
                else:
                    # Use the traditional file-based approach
                    if os.path.exists(self.credentials_path):
                        flow = InstalledAppFlow.from_client_secrets_file(
                            self.credentials_path, self.SCOPES)
                        creds = flow.run_local_server(port=0)

                        # Save the credentials for next run
                        with open(self.token_path, 'wb') as token:
                            pickle.dump(creds, token)
                    else:
                        raise FileNotFoundError(
                            f"No Gmail credentials found. Please set up credentials at {self.credentials_path} "
                            f"or set GMAIL_CLIENT_ID and GMAIL_CLIENT_SECRET in your environment.")

        return build('gmail', 'v1', credentials=creds)

    def load_processed_ids(self):
        """
        Load previously processed email IDs from a file to avoid duplicates.
        """
        processed_file = self.vault_path / '.gmail_processed_ids'
        if processed_file.exists():
            with open(processed_file, 'r') as f:
                for line in f:
                    self.processed_ids.add(line.strip())

    def save_processed_ids(self):
        """
        Save processed email IDs to a file.
        """
        processed_file = self.vault_path / '.gmail_processed_ids'
        with open(processed_file, 'a') as f:
            for email_id in self.processed_ids:
                f.write(f"{email_id}\n")

    def check_for_updates(self) -> list:
        """
        Check for new important emails in Gmail.

        Returns:
            list: List of new email messages that need processing
        """
        try:
            # Query for unread important emails
            results = self.service.users().messages().list(
                userId='me',
                q='is:unread is:important after:2026-01-01',
                maxResults=10  # Limit to avoid processing too many at once
            ).execute()

            messages = results.get('messages', [])
            new_messages = []

            for message in messages:
                email_id = message['id']
                if email_id not in self.processed_ids:
                    # Get the full message
                    full_message = self.service.users().messages().get(
                        userId='me',
                        id=email_id
                    ).execute()
                    new_messages.append(full_message)
                    self.processed_ids.add(email_id)

            # Save the new processed IDs
            if new_messages:
                self.save_processed_ids()

            return new_messages

        except Exception as e:
            self.logger.error(f"Error checking Gmail: {e}")
            return []

    def create_action_file(self, message) -> Path:
        """
        Create an action file from a Gmail message.

        Args:
            message: The Gmail message object

        Returns:
            Path: Path to the created action file
        """
        # Extract message headers
        headers = {h['name']: h['value'] for h in message['payload'].get('headers', [])}

        # Extract message body
        body = self._extract_message_body(message)

        # Create metadata for the action file
        metadata = {
            'type': 'email',
            'from': headers.get('From', 'Unknown'),
            'subject': headers.get('Subject', 'No Subject'),
            'received': datetime.now().isoformat(),
            'priority': 'high',
            'status': 'pending',
            'gmail_id': message['id']
        }

        # Create the action file content
        content = (self.generate_yaml_frontmatter(metadata) +
                   f"## Email Content\n\n{body}\n\n" +
                   "## Suggested Actions\n" +
                   "- [ ] Review and respond appropriately\n" +
                   "- [ ] Follow Company Handbook guidelines\n" +
                   "- [ ] Archive after processing if appropriate\n")

        # Create the file path
        safe_subject = "".join(c for c in headers.get('Subject', 'No Subject') if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if not safe_subject:
            safe_subject = "email"
        filepath = self.needs_action / f"GMAIL_{message['id']}_{safe_subject[:50]}.md"

        # Write the content to the file
        filepath.write_text(content)

        return filepath

    def _extract_message_body(self, message):
        """
        Extract the body of the email message.

        Args:
            message: The Gmail message object

        Returns:
            str: The email body text
        """
        import base64

        # Try to get the plain text body
        for part in message['payload'].get('parts', []):
            if part['mimeType'] == 'text/plain':
                body_data = part['body']['data']
                # Decode the base64 encoded body
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                return body

        # If plain text not found, try HTML and strip tags
        for part in message['payload'].get('parts', []):
            if part['mimeType'] == 'text/html':
                import html
                body_data = part['body']['data']
                body = base64.urlsafe_b64decode(body_data).decode('utf-8')
                # Strip HTML tags
                from html import unescape
                import re
                clean_body = re.sub('<[^<]+?>', '', body)
                return unescape(clean_body)

        # If no body found, return snippet
        return message.get('snippet', 'No body content available')


def main():
    """
    Main function to run the Gmail watcher standalone.
    """
    import os

    # Use vault path from environment or default to current directory
    vault_path = os.getenv('VAULT_PATH', '.')

    # Create and start the watcher
    try:
        watcher = GmailWatcher(vault_path)
        watcher.run()
    except Exception as e:
        print(f"Error starting Gmail watcher: {e}")
        print("Make sure you have properly configured Gmail API credentials.")


if __name__ == "__main__":
    main()