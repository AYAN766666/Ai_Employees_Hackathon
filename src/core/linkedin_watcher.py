"""
LinkedIn Watcher for the AI Employee system.
Monitors LinkedIn for new messages, connection requests, and other activity.
"""

import os
import time
import requests
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv
from .base_watcher import BaseWatcher

# Load environment variables
load_dotenv()


class LinkedInWatcher(BaseWatcher):
    """
    LinkedIn Watcher implementation that monitors LinkedIn for new activity.
    """

    def __init__(self, vault_path: str, access_token: str = None, check_interval: int = 300):
        super().__init__(vault_path, check_interval)
        self.access_token = access_token or os.getenv('LINKEDIN_ACCESS_TOKEN')
        if not self.access_token:
            raise ValueError("LinkedIn access token is required. Set LINKEDIN_ACCESS_TOKEN in your environment.")

        self.api_url = "https://api.linkedin.com/v2"
        self.headers = {
            'Authorization': f'Bearer {self.access_token}',
            'X-Restli-Protocol-Version': '2.0.0',
            'Content-Type': 'application/json'
        }
        self.processed_ids = set()
        self.load_processed_ids()

    def load_processed_ids(self):
        """
        Load previously processed LinkedIn item IDs from a file to avoid duplicates.
        """
        processed_file = self.vault_path / '.linkedin_processed_ids'
        if processed_file.exists():
            with open(processed_file, 'r') as f:
                for line in f:
                    self.processed_ids.add(line.strip())

    def save_processed_ids(self):
        """
        Save processed LinkedIn item IDs to a file.
        """
        processed_file = self.vault_path / '.linkedin_processed_ids'
        with open(processed_file, 'a') as f:
            for item_id in self.processed_ids:
                f.write(f"{item_id}\n")

    def make_api_request(self, endpoint: str, params: dict = None) -> dict:
        """
        Make a request to the LinkedIn API.

        Args:
            endpoint (str): The API endpoint to call
            params (dict): Additional parameters for the request

        Returns:
            dict: The API response
        """
        if params is None:
            params = {}

        url = f"{self.api_url}/{endpoint}"

        try:
            response = requests.get(url, params=params, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"LinkedIn API error: {e}")
            return {}

    def make_post_request(self, endpoint: str, data: dict = None) -> dict:
        """
        Make a POST request to the LinkedIn API.

        Args:
            endpoint (str): The API endpoint to call
            data (dict): Data to send in the request

        Returns:
            dict: The API response
        """
        if data is None:
            data = {}

        url = f"{self.api_url}/{endpoint}"

        try:
            response = requests.post(url, json=data, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"LinkedIn API POST error: {e}")
            return {}

    def check_for_updates(self) -> list:
        """
        Check for new LinkedIn activity (messages, connection requests, etc.).

        Returns:
            list: List of new LinkedIn items that need processing
        """
        try:
            new_items = []

            # Check for new messages
            messages = self.check_new_messages()
            new_items.extend(messages)

            # Check for new connection requests
            connections = self.check_new_connections()
            new_items.extend(connections)

            return new_items

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn: {e}")
            return []

    def check_new_messages(self) -> list:
        """
        Check for new messages in LinkedIn inbox.

        Returns:
            list: List of new messages
        """
        try:
            # LinkedIn doesn't have a simple messages API endpoint
            # For this implementation, we'll use the activity feed to find messages
            endpoint = "networkUpdates"
            params = {
                'q': 'share',
                'count': '10'
            }

            response = self.make_api_request(endpoint, params)
            updates = response.get('elements', [])

            new_messages = []
            for update in updates:
                update_id = update.get('id', 'unknown')
                if update_id not in self.processed_ids:
                    # Create a message-like object from the update
                    message = {
                        'id': update_id,
                        'type': 'linkedin_message',
                        'update': update,
                        'timestamp': datetime.now().isoformat()
                    }
                    new_messages.append(message)
                    self.processed_ids.add(update_id)

            return new_messages

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn messages: {e}")
            return []

    def check_new_connections(self) -> list:
        """
        Check for new connection requests.

        Returns:
            list: List of new connection requests
        """
        try:
            # LinkedIn API for connection requests is limited
            # We'll check for network updates that might indicate connection requests
            endpoint = "networkUpdates"
            params = {
                'q': 'connection',
                'count': '10'
            }

            response = self.make_api_request(endpoint, params)
            updates = response.get('elements', [])

            new_connections = []
            for update in updates:
                update_id = update.get('id', 'unknown')
                if update_id not in self.processed_ids:
                    # Create a connection-like object from the update
                    connection = {
                        'id': update_id,
                        'type': 'linkedin_connection',
                        'update': update,
                        'timestamp': datetime.now().isoformat()
                    }
                    new_connections.append(connection)
                    self.processed_ids.add(update_id)

            return new_connections

        except Exception as e:
            self.logger.error(f"Error checking LinkedIn connections: {e}")
            return []

    def create_action_file(self, item) -> Path:
        """
        Create an action file from a LinkedIn item.

        Args:
            item: The LinkedIn item (message or connection)

        Returns:
            Path: Path to the created action file
        """
        item_type = item.get('type', 'linkedin_item')
        item_id = item.get('id', 'unknown')

        # Create metadata for the action file
        metadata = {
            'type': item_type,
            'linkedin_id': item_id,
            'received': datetime.now().isoformat(),
            'priority': 'medium',  # LinkedIn items are typically medium priority
            'status': 'pending'
        }

        # Extract relevant information based on item type
        content_parts = []

        if item_type == 'linkedin_message':
            update = item.get('update', {})
            update_content = update.get('updateContent', {})

            content_parts.extend([
                f"## LinkedIn Message/Update\n\n",
                f"**ID**: {item_id}\n",
                f"**Content**: {str(update)[:500]}\n\n"  # Limit content to avoid very long files
            ])

        elif item_type == 'linkedin_connection':
            update = item.get('update', {})

            content_parts.extend([
                f"## LinkedIn Connection Request\n\n",
                f"**ID**: {item_id}\n",
                f"**Update**: {str(update)[:500]}\n\n"  # Limit content to avoid very long files
            ])

        # Create the action file content
        content = self.generate_yaml_frontmatter(metadata)
        content += "".join(content_parts)
        content += (
            "## Suggested Actions\n"
            "- [ ] Review and respond appropriately\n"
            "- [ ] Follow Company Handbook guidelines\n"
            "- [ ] Determine if action is needed\n"
        )

        # Create the file path
        safe_title = "".join(c for c in (f"linkedin_{item_type}"[:30]) if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if not safe_title:
            safe_title = "linkedin_item"
        filepath = self.needs_action / f"LINKEDIN_{item_id}_{safe_title[:50]}.md"

        # Write the content to the file
        filepath.write_text(content)

        return filepath

    def post_to_linkedin(self, text: str, visibility: str = "PUBLIC") -> dict:
        """
        Post a message to LinkedIn.

        Args:
            text (str): The text to post
            visibility (str): The visibility of the post (PUBLIC, CONNECTIONS_ONLY)

        Returns:
            dict: The response from LinkedIn API
        """
        try:
            # First, create the text entity
            text_entity_data = {
                "text": text,
                "trackingId": f"tracking-{datetime.now().isoformat()}"
            }

            text_response = self.make_post_request("text", text_entity_data)
            text_entity_urn = text_response.get("value", {}).get("urn")

            if not text_entity_urn:
                raise Exception("Failed to create text entity")

            # Then, create the share
            owner_urn = f"urn:li:person:{os.getenv('LINKEDIN_PERSON_ID', 'me')}"
            share_data = {
                "author": owner_urn,
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": text
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": visibility
                }
            }

            share_response = self.make_post_request("ugcPosts", share_data)
            return share_response

        except Exception as e:
            self.logger.error(f"Error posting to LinkedIn: {e}")
            return {}


def main():
    """
    Main function to run the LinkedIn watcher standalone.
    """
    import os

    # Use vault path from environment or default to current directory
    vault_path = os.getenv('VAULT_PATH', '.')

    # Create and start the watcher
    try:
        watcher = LinkedInWatcher(vault_path)
        watcher.run()
    except Exception as e:
        print(f"Error starting LinkedIn watcher: {e}")
        print("Make sure you have properly configured LinkedIn API credentials.")


if __name__ == "__main__":
    main()