# Personal AI Employee Development Guidelines

Auto-generated from all feature plans. Last updated: 2026-02-17

## Active Technologies

- Python 3.11 + OpenAI SDK, python-dotenv (1-ai-employee-governance)
- File-based storage (1-ai-employee-governance)
- PyYAML for YAML parsing (email/WhatsApp enhancements)
- Gmail API integration (email_mcp)
- File-based WhatsApp monitoring (whatsapp_monitor)

## Project Structure

```text
src/
├── core/
│   ├── email_mcp.py        # Email sending module with approval workflow
│   ├── whatsapp_monitor.py # WhatsApp message monitoring and task creation
│   ├── task_processor.py   # Main orchestrator (enhanced)
│   ├── file_manager.py
│   ├── logger.py
│   └── constitution_enforcer.py
├── agents/
├── models/
├── api/
│   └── task_routes.py      # New API endpoints (email, WhatsApp)
├── utils/
└── config/
```

## Commands

cd src; pytest; ruff check .

## New Features

### Email Sending Module (email_mcp.py)
- Draft and send emails via Gmail API
- Approval-based execution workflow
- YAML frontmatter parsing for email parameters
- Credential validation from .env file
- Logging of all email actions

### WhatsApp Monitoring Module (whatsapp_monitor.py)
- Monitor for incoming WhatsApp messages (file-based simulation)
- Create tasks from detected messages based on content patterns
- Prioritization of tasks based on message urgency
- Support for multiple message types

### API Endpoints Added
- POST `/email/send` - Create email approval requests
- POST `/whatsapp/start-monitoring` - Start WhatsApp monitoring
- POST `/whatsapp/simulate-message` - Simulate incoming WhatsApp messages

### Enhanced Task Processing
- Added processing for email tasks in Approved folder
- Support for YAML frontmatter in task files
- Improved task metadata handling
- Better error handling and logging

## Code Style

Python 3.11: Follow standard conventions

## Environment Variables

Create a `.env` file with the following variables:

```env
GEMINI_API_KEY=your_gemini_api_key
MODEL_NAME=models/gemini-pro
DEBUG=false

# For email functionality
GMAIL_ADDRESS=your_gmail_address
GMAIL_APP_PASSWORD=your_gmail_app_password

# For WhatsApp functionality
WHATSAPP_TOKEN=your_whatsapp_token
WHATSAPP_PHONE_NUMBER_ID=your_whatsapp_phone_number_id
```

## Recent Changes

- 1-ai-employee-governance: Added Python 3.11 + OpenAI SDK, python-dotenv
- 1-ai-employee-governance: Added File-based storage
- Email and WhatsApp enhancement: Added email_mcp, whatsapp_monitor modules
- Email and WhatsApp enhancement: Enhanced task processor with email approval workflow
- Email and WhatsApp enhancement: Added API endpoints for new functionality

<!-- MANUAL ADDITIONS START -->
<!-- MANUAL ADDITIONS END -->