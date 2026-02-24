"""
Facebook Watcher for the AI Employee system.
Monitors Facebook for new messages, comments, and posts that require attention.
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


class FacebookWatcher(BaseWatcher):
    """
    Facebook Watcher implementation that monitors Facebook for new activity.
    """

    def __init__(self, vault_path: str, access_token: str = None, check_interval: int = 300):
        super().__init__(vault_path, check_interval)
        self.access_token = access_token or os.getenv('FACEBOOK_ACCESS_TOKEN')
        if not self.access_token:
            raise ValueError("Facebook access token is required. Set FACEBOOK_ACCESS_TOKEN in your environment.")

        self.graph_api_url = "https://graph.facebook.com/v18.0"
        self.page_id = os.getenv('FACEBOOK_PAGE_ID', 'me')  # Default to user's feed
        self.last_check_time = None
        self.processed_ids = set()
        self.load_processed_ids()

    def load_processed_ids(self):
        """
        Load previously processed Facebook item IDs from a file to avoid duplicates.
        """
        processed_file = self.vault_path / '.facebook_processed_ids'
        if processed_file.exists():
            with open(processed_file, 'r') as f:
                for line in f:
                    self.processed_ids.add(line.strip())

    def save_processed_ids(self):
        """
        Save processed Facebook item IDs to a file.
        """
        processed_file = self.vault_path / '.facebook_processed_ids'
        with open(processed_file, 'a') as f:
            for item_id in self.processed_ids:
                f.write(f"{item_id}\n")

    def make_api_request(self, endpoint: str, params: dict = None) -> dict:
        """
        Make a request to the Facebook Graph API.

        Args:
            endpoint (str): The API endpoint to call
            params (dict): Additional parameters for the request

        Returns:
            dict: The API response
        """
        if params is None:
            params = {}

        params['access_token'] = self.access_token

        url = f"{self.graph_api_url}/{endpoint}"

        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Facebook API error: {e}")
            return {}

    def check_for_updates(self) -> list:
        """
        Check for new Facebook activity (messages, comments, mentions).

        Returns:
            list: List of new Facebook items that need processing
        """
        try:
            new_items = []

            # Check for new messages
            messages = self.check_new_messages()
            new_items.extend(messages)

            # Check for new comments on posts
            comments = self.check_new_comments()
            new_items.extend(comments)

            # Check for new posts/mentions
            posts = self.check_new_posts()
            new_items.extend(posts)

            return new_items

        except Exception as e:
            self.logger.error(f"Error checking Facebook: {e}")
            return []

    def check_new_messages(self) -> list:
        """
        Check for new messages in Facebook inbox.

        Returns:
            list: List of new messages
        """
        try:
            # Get conversations
            endpoint = f"{self.page_id}/conversations"
            params = {
                'fields': 'id,snippet,updated_time,senders,messages.limit(10)'
            }

            response = self.make_api_request(endpoint, params)
            conversations = response.get('data', [])

            new_messages = []
            for conv in conversations:
                # Get latest messages in conversation
                conv_id = conv['id']
                conv_messages = conv.get('messages', {}).get('data', [])

                for msg in conv_messages:
                    msg_id = msg['id']
                    if msg_id not in self.processed_ids:
                        # Add metadata to message
                        msg['conversation_id'] = conv_id
                        msg['type'] = 'facebook_message'
                        new_messages.append(msg)
                        self.processed_ids.add(msg_id)

            return new_messages

        except Exception as e:
            self.logger.error(f"Error checking Facebook messages: {e}")
            return []

    def check_new_comments(self) -> list:
        """
        Check for new comments on Facebook posts.

        Returns:
            list: List of new comments
        """
        try:
            # Get user's posts and check for new comments
            endpoint = f"{self.page_id}/posts"
            params = {
                'fields': 'id,comments.limit(10).filter(stream),created_time,message'
            }

            response = self.make_api_request(endpoint, params)
            posts = response.get('data', [])

            new_comments = []
            for post in posts:
                post_id = post['id']
                comments_data = post.get('comments', {})
                comments = comments_data.get('data', [])

                for comment in comments:
                    comment_id = comment['id']
                    if comment_id not in self.processed_ids:
                        # Add metadata to comment
                        comment['post_id'] = post_id
                        comment['type'] = 'facebook_comment'
                        new_comments.append(comment)
                        self.processed_ids.add(comment_id)

            return new_comments

        except Exception as e:
            self.logger.error(f"Error checking Facebook comments: {e}")
            return []

    def check_new_posts(self) -> list:
        """
        Check for new posts on the user's timeline.

        Returns:
            list: List of new posts
        """
        try:
            # Get recent posts from the user's feed
            endpoint = f"{self.page_id}/feed"
            params = {
                'fields': 'id,from,message,created_time,likes.summary(true),comments.summary(true)'
            }

            response = self.make_api_request(endpoint, params)
            posts = response.get('data', [])

            new_posts = []
            for post in posts:
                post_id = post['id']
                if post_id not in self.processed_ids:
                    post['type'] = 'facebook_post'
                    new_posts.append(post)
                    self.processed_ids.add(post_id)

            return new_posts

        except Exception as e:
            self.logger.error(f"Error checking Facebook posts: {e}")
            return []

    def create_action_file(self, item) -> Path:
        """
        Create an action file from a Facebook item.

        Args:
            item: The Facebook item (message, comment, or post)

        Returns:
            Path: Path to the created action file
        """
        item_type = item.get('type', 'facebook_item')
        item_id = item.get('id', 'unknown')

        # Create metadata for the action file
        metadata = {
            'type': item_type,
            'facebook_id': item_id,
            'received': datetime.now().isoformat(),
            'priority': 'medium',  # Facebook items are typically medium priority
            'status': 'pending'
        }

        # Extract relevant information based on item type
        content_parts = []

        if item_type == 'facebook_message':
            sender_name = "Unknown"
            if 'senders' in item and 'data' in item['senders']:
                sender_data = item['senders']['data'][0] if item['senders']['data'] else {}
                sender_name = sender_data.get('name', 'Unknown')

            message_text = item.get('snippet', 'No message content')
            content_parts.extend([
                f"## Facebook Message\n\n",
                f"**From**: {sender_name}\n",
                f"**Message**: {message_text}\n\n"
            ])

        elif item_type == 'facebook_comment':
            post_id = item.get('post_id', 'unknown')
            from_user = item.get('from', {}).get('name', 'Unknown')
            comment_text = item.get('message', 'No comment content')

            content_parts.extend([
                f"## Facebook Comment\n\n",
                f"**On Post**: {post_id}\n",
                f"**From**: {from_user}\n",
                f"**Comment**: {comment_text}\n\n"
            ])

        elif item_type == 'facebook_post':
            from_user = item.get('from', {}).get('name', 'Unknown')
            post_message = item.get('message', 'No post content')

            content_parts.extend([
                f"## Facebook Post\n\n",
                f"**From**: {from_user}\n",
                f"**Post**: {post_message}\n\n"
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
        safe_title = "".join(c for c in (item.get('snippet', item.get('message', ''))[:30] or 'facebook_item') if c.isalnum() or c in (' ', '-', '_')).rstrip()
        if not safe_title:
            safe_title = "facebook_item"
        filepath = self.needs_action / f"FACEBOOK_{item_id}_{safe_title[:50]}.md"

        # Write the content to the file
        filepath.write_text(content)

        return filepath


def main():
    """
    Main function to run the Facebook watcher standalone.
    """
    import os

    # Use vault path from environment or default to current directory
    vault_path = os.getenv('VAULT_PATH', '.')

    # Create and start the watcher
    try:
        watcher = FacebookWatcher(vault_path)
        watcher.run()
    except Exception as e:
        print(f"Error starting Facebook watcher: {e}")
        print("Make sure you have properly configured Facebook API credentials.")


if __name__ == "__main__":
    main()