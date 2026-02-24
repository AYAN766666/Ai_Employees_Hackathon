# API Contract: Personal AI Employee Governance

## Task Processing API

### POST /tasks
**Description**: Submit a new task for processing by the AI employee system

**Request**:
```json
{
  "content": "Client invoice overdue. Send reminder.",
  "source": "user_input"
}
```

**Response** (201 Created):
```json
{
  "task_id": "task_001",
  "status": "created",
  "folder": "/Needs_Action",
  "message": "Task created and placed in Needs_Action folder for processing"
}
```

### GET /tasks/{task_id}
**Description**: Retrieve information about a specific task

**Response** (200 OK):
```json
{
  "task_id": "task_001",
  "content": "Client invoice overdue. Send reminder.",
  "priority": "P2",
  "category": "financial",
  "risk_level": "high",
  "approval_status": "required",
  "execution_status": "pending",
  "folder_path": "/Pending_Approval",
  "created_at": "2026-02-16T10:00:00Z",
  "updated_at": "2026-02-16T10:05:00Z",
  "plan": [
    "Identify client details",
    "Draft reminder email",
    "Review tone and content",
    "Prepare for sending"
  ]
}
```

### POST /tasks/{task_id}/classify
**Description**: Classify a task by priority and category

**Response** (200 OK):
```json
{
  "task_id": "task_001",
  "priority": "P2",
  "category": "financial",
  "reasoning": "Financial task related to client payment, medium priority"
}
```

### POST /tasks/{task_id}/assess-risk
**Description**: Assess risk level and determine approval requirements

**Response** (200 OK):
```json
{
  "task_id": "task_001",
  "risk_level": "high",
  "approval_required": true,
  "reason": "Financial transaction related to client payment"
}
```

### GET /briefings/latest
**Description**: Retrieve the latest executive briefing

**Response** (200 OK):
```json
{
  "briefing_id": "briefing_001",
  "created_at": "2026-02-16T09:00:00Z",
  "period": "weekly",
  "total_tasks": 25,
  "completed_tasks": 18,
  "pending_tasks": 7,
  "risk_incidents": 3,
  "tasks_by_priority": {
    "P1": 2,
    "P2": 8,
    "P3": 12,
    "P4": 3
  },
  "tasks_by_category": {
    "financial": 10,
    "admin": 8,
    "communication": 7
  },
  "recommendations": [
    "High volume of financial approvals indicates need for delegated authority",
    "Consider automating invoice reminders for overdue payments under $1000"
  ],
  "kpi_metrics": {
    "task_completion_rate": 0.72,
    "avg_response_time": 4.5,
    "revenue_growth_rate": 0.05
  }
}
```

### GET /logs
**Description**: Retrieve system logs

**Query Parameters**:
- `limit`: Number of logs to return (default: 50)
- `task_id`: Filter by specific task ID
- `date_from`: Filter logs from specific date
- `date_to`: Filter logs to specific date

**Response** (200 OK):
```json
{
  "logs": [
    {
      "log_id": "log_001",
      "timestamp": "2026-02-16T10:00:05Z",
      "task_id": "task_001",
      "agent_name": "classifier",
      "priority": "P2",
      "risk_level": "high",
      "action_taken": "Classified task as financial, P2 priority",
      "approval_status": "required",
      "execution_status": "pending",
      "error_code": null
    }
  ]
}
```