"""
Simple Facebook test - shows progress
"""
import sys
import os
from pathlib import Path

# Force reload .env
from dotenv import load_dotenv
load_dotenv(override=True)

sys.path.insert(0, str(Path(__file__).parent / 'src'))

print("Loading Facebook MCP...")

from src.core.logger import Logger
from src.core.file_manager import FileManager
from src.core.facebook_mcp import FacebookMCP

print("Creating Facebook instance...")

logger = Logger()
file_manager = FileManager()
facebook = FacebookMCP(logger, file_manager)

print(f"Email: {facebook.email}")
print(f"Enabled: {facebook.enabled}")
print("\nStarting Facebook post...")

post_text = "Testing Facebook automation! #test"

result = facebook.post_to_facebook(post_text)

print(f"\nResult: {result}")
