# Quickstart Guide: Personal AI Employee Governance

## Prerequisites

- Python 3.11 or higher
- UV package manager
- Access to Gemini API (with API key)
- Git

## Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ai-employee
```

### 2. Install UV Package Manager
```bash
# Install UV
pip install uv
```

### 3. Initialize Virtual Environment
```bash
uv init
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

### 4. Install Dependencies
```bash
uv pip install openai python-dotenv
```

### 5. Configure Environment Variables
Create a `.env` file in the project root:
```env
GEMINI_API_KEY=your_gemini_api_key_here
OPENAI_API_KEY=your_gemini_api_key_here
MODEL_NAME=models/gemini-pro  # Or whatever Gemini model you want to use
```

### 6. Create Required Directories
```bash
mkdir -p Needs_Action Plans Pending_Approval Approved Done logs Briefings
```

## Running the AI Employee

### 1. Start the System
```bash
python main.py
```

### 2. Submit a Task
Place a text file with your task in the `Needs_Action` folder:
```bash
echo "Client invoice overdue. Send reminder." > Needs_Action/task_1.txt
```

Or use the API:
```bash
curl -X POST http://localhost:8000/tasks \
  -H "Content-Type: application/json" \
  -d '{"content": "Client invoice overdue. Send reminder.", "source": "user"}'
```

## Folder Structure & Workflow

The system follows a specific workflow using these folders:

1. **`/Needs_Action`**: New tasks are placed here when submitted
2. **`/Plans`**: Tasks move here after the planner agent creates execution steps
3. **`/Pending_Approval`**: Tasks requiring approval are placed here for human review
4. **`/Approved`**: Tasks that have received human approval (manually move from Pending_Approval)
5. **`/Done`**: Completed tasks are moved here
6. **`/logs`**: All system actions are logged here
7. **`/Briefings`**: Executive briefings are generated here

## Multi-Agent Architecture

The system uses specialized agents for different functions:

- **Task Classifier Agent**: Determines task priority and category
- **Planner Agent**: Creates step-by-step execution plans
- **Risk Analyzer Agent**: Assesses risk level and approval requirements
- **Execution Agent**: Simulates task execution (or waits for approval)
- **Executive Briefing Agent**: Generates weekly reports

## Environment Variables

- `GEMINI_API_KEY`: Your Gemini API key for AI processing
- `MODEL_NAME`: Name of the Gemini model to use (default: models/gemini-pro)
- `DEBUG`: Set to "true" for verbose logging (default: false)

## Example Task Flow

1. User submits: "Send marketing email to all customers"
2. Task placed in `/Needs_Action`
3. Classifier determines: Priority P2, Category communication
4. Risk analyzer determines: High risk, approval required
5. Task moved to `/Pending_Approval`
6. User reviews and moves task to `/Approved`
7. Execution agent simulates sending email
8. Task moved to `/Done`
9. Log entry created in `/logs`
10. Task summary potentially included in executive briefing