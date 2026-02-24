---
id: 2
title: Create AI Employee Spec
stage: spec
date: 2026-02-16
surface: agent
model: claude-sonnet-4-5-20250929
feature: ai-employee-governance
branch: 1-ai-employee-governance
user: user
command: /sp.specify
labels: [specification, ai-employee, multi-agent, governance]
links:
  spec: specs/1-ai-employee-governance/spec.md
  ticket: null
  adr: null
  pr: null
files:
  - specs/1-ai-employee-governance/spec.md
  - specs/1-ai-employee-governance/checklists/requirements.md
tests:
  - none
---

## Prompt

```text
---
document_type: technical_specification
project_name: Personal AI Employee
stack: Python + OpenAI SDK (Gemini backend)
environment: Local (UV managed)
model: gemini-2.0-flash
mode: hackathon-demo
---

# 1. Objective

This document defines the exact technical implementation of the AI Employee system.

The system will:

- Run locally
- Use Python
- Use OpenAI SDK interface
- Connect to Gemini via OpenAI-compatible endpoint
- Support multi-agent structure
- Follow SP.Constitution governance rules

---

# 2. Project Setup (UV Based)

## Step 1: Initialize Project

uv init ai-employee
cd ai-employee

## Step 2: Create Virtual Environment

uv venv
source .venv/bin/activate     (Mac/Linux)
.venv\Scripts\activate        (Windows)

## Step 3: Install Dependencies

uv add openai python-dotenv asyncio

If agents module required:
uv add openai-agents

---

# 3. Environment Configuration

Create file:

.env

Add:

GEMINI_API_KEY=your_actual_key_here

---

# 4. Folder Structure

ai-employee/
│
├── main.py
├─ # 1. Load API Key
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    raise ValueError("GEMINI_API_KEY missing")

# 2. Create Gemini Client
external_client = AsyncOpenAI(
    api_key=api_key,
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

# 3. Define Model
model = OpenAIChatCompletionsModel(
    model="gemini-2.0-flash",
    openai_client=external_client
)

# 4. Run Configuration
run_config = RunConfig(
    model=model,
    model_provider=external_client,
    tracing_disabled=True
)

# 5. Agents
arabic_translator = Agent(
    name="Arabic Translator",
    instructions="Translate the user's input into Arabic."
)

urdu_translator = Agent(
    name="Urdu Translator",
    instructions="Translate the user's input into Urdu."
)

french_translator = Agent(
    name="French Translator",
    instructions="Translate the user's input into French."
)

# 6. Example Execution
result = await Runner.run(
    arabic_translator,
    input="Hello, how are you?",
    run_config=run_config
)

pri ---
document_type: hackathon_specification
project_name: Personal AI Employee (Digital FTE)
batch: Speck-Ket 7
mode: local-agent
stack: Python + OpenAI SDK + Gemini (OpenAI-compatible)
environment: UV managed local runtime
---

# 1. Hackathon Objective

Build a Personal AI Employee that:

- Operates autonomously
- Follows governance rules (SP.Constitution)
- Uses multi-agent architecture
- Demonstrates structured decision-making
- Simulates business automation
- Generates executive intelligence

The system must function locally and demonstrate:

Detection → Planning → Approval → Execution → Logging → Reporting

---

# 2. Problem Statement

Modern professionals suffer from:

- Task overload
- Email chaos
- Missed follow-ups
- Financial blind spots
- No structured executive reporting

The AI Employee solves this by:

- Structuring incoming tasks
- Prioritizing intelligently
- Generating action plans
- Requiring approval for sensitive actions
- Producing weekly CEO briefing

---

# 3. System Architecture Overview

Layer 1 – Input Layer
- Manual input
- File drop
- Simulated email

Layer 2 – Intelligence Layer
- Gemini via OpenAI SDK
- Multi-agent architecture

Layer 3 – Governance Layer
- SP.Constitution enforcement
- Approval policy
- Risk classification

Layer 4 – Execution Layer
- File movement
- Log generation
- Report generation

Layer 5 – Reporting Layer
- Daily Summary
- Weekly CEO Briefing

---

# 4. Technical Stack

Language: Python
Environment Manager: UV
Model: gemini-2.0-flash
SDK: OpenAI Python SDK
Mode: OpenAI-compatible Gemini endpoint

---

# 5. Required Deliverables

1. SP.Constitution.md
2. SP.Specify.md
3. Working main.py
4. Folder-based task system
5. Logging system
6. CEO briefing generator
7. Live demo execution

---

# 6. What Must Work in Demo

✔ Agent receives task
✔ Classifies priority
✔ Generates execution plan
✔ Checks approval requirement
✔ Logs action
✔ Produces summary

External integrations may be simulated.

---

# 7. Multi-Agent Design

Agents Required:

1. Task Classifier Agent
2. Planner Agent
3. Risk Analyzer Agent
4. Translator Agent (demo)
5. Executive Briefing Agent

Each agent must:
- Have clear role
- Have clear instructions
- Not overlap responsibilities

---

# 8. Execution Timeline During Hackathon

Step 1 – Show Constitution
Explain governance model

Step 2 – Show Specification
Explain architecture

Step 3 – Run System
Execute python main.py

Step 4 – Input Task Example:
"Client invoice overdue. Send reminder."

System should:

1. Detect task
2. Classify as P2
3. Identify financial risk
4. Generate draft reminder
5. Place in Pending_Approval
6. Log action

Step 5 – Move to Approved
System executes simulated send
Logs completion

Step 6 – Generate CEO Briefing

---

# 9. Runtime Flow (Detailed)

When main.py runs:

1. Load environment variables
2. Validate GEMINI_API_KEY
3. Initialize AsyncOpenAI client
4. Attach Gemini model
5. Create RunConfig
6. Initialize agents
7. Await user input
8. Send input to classifier agent
9. Receive classification
10. Send to planner agent
11. Receive structured plan
12. Send to risk analyzer
13. Determine approval requirement
14. Execute or queue
15. Log action
16. Update dashboard

---

# 10. Governance Enforcement

System must check:

- Is task financial?
- Is task external?
- Is task high-risk?

If YES:
→ Move to /Pending_Approval

If NO:
→ Execute directly

No task bypasses this rule.

---

# 11. Logging Requirements

Each action must log:

timestamp
task_id
priority
risk_level
approval_status
execution_status

Logs saved in:
/logs/

---

# 12. CEO Briefing Structure

Generated every Sunday:

Sections:
- Total Tasks
- Completed Tasks
- Pending Tasks
- Risk Incidents
- Financial Overview (simulated)
- Efficiency Score
- Strategic Recommendations

---

# 13. Hackathon Scoring Strategy

Judges evaluate:

Innovation
Structure
Clarity
Technical correctness
Scalability
Governance maturity

To maximize score:

- Emphasize architecture
- Show disciplined syste ---
document_type: hackathon_master_specification
project_name: Personal AI Employee (Digital FTE)
version: 2.0
execution_mode: local_agent
stack: Python + OpenAI SDK + Gemini (OpenAI-compatible)
environment: UV managed
authority: follows SP.Constitution
---

# SECTION 1 — OVERALL MISSION

Goal:
Build a governed Digital Employee that:

- Accepts tasks
- Classifies priority
- Assesses risk
- Requires approval when necessary
- Logs all actions
- Generates executive intelligence

System must demonstrate structured intelligence — not chatbot behavior.

---

# SECTION 2 — DEVELOPMENT PHASE PLAN (Before Hackathon)

## STEP 1 — Project Initialization

1. uv init ai-employee
2. cd ai-employee
3. uv venv
4. activate virtual environment
5. uv add openai python-dotenv

Objective:
Environment ready before hackathon day.

---

## STEP 2 — Folder System Setup

Create:

/Needs_Action
/Plans
/Pending_Approval
/Approved
/Done
/logs
/Briefings

Objective:
Governance-ready filesystem.

---

## STEP 3 — Environment Configuration

Create .env

Add:
GEMINI_API_KEY=your_key

Test loading:
- Write small script
- Print api key
- Ensure no error

Objective:
Avoid API error during demo.

---

## STEP 4 — Gemini Client Configuration

When system starts:

1. Load .env
2. Validate key
3. Create AsyncOpenAI client
4. Attach Gemini model
5. Create RunConfig

If any failure:
System must stop and display clear error.

---

# SECTION 3 — AGENT ARCHITECTURE (Exact Behavior)

## Agent 1: Task Classifier

Input: Raw user task
Output:
{
  priority: P1/P2/P3/P4,
  category: financial/admin/communication,
  urgency_reason: text
}

Executed immediately after input.

---

## Agent 2: Planner

Input: Classified task
Output:
Step-by-step execution plan

Must generate:
- Clear action steps
- Identify if external communication required

---

## Agent 3: Risk Analyzer

Input: Plan
Output:
{
  risk_level: low/medium/high,
  approval_required: true/false,
  reason
}

If approval_required = true
→ move task to /Pending_Approval

If false
→ continue execution

---

## Agent 4: Execution Agent

If approval not required:
- Execute simulated action
- Move to /Done
- Log result

If approval required:
- Wait until file moved to /Approved
- Then execute

---

## Agent 5: Executive Briefing Agent

Triggered:
- Manually during demo
- Or simulated Sunday trigger

Generates:
- Total tasks
- Completed tasks
- Pending tasks
- Risk events
- Strategic recommendations

Save to:
/Briefings/YYYY-MM-DD.md

---

# SECTION 4 — RUNTIME FLOW (EXACT ORDER)

When python main.py runs:

1. System boots
2. Load environment variables
3. Validate GEMINI_API_KEY
4. Initialize Gemini client
5. Initialize model
6. Create RunConfig
7. Initialize all agents
8. Print: "AI Employee Ready"

When user enters task:

9. Save task to /Needs_Action
10. Send task to Task Classifier
11. Receive classification
12. Send to Planner
13. Receive plan
14. Send to Risk Analyzer
15. Receive risk decision

IF approval_required:
16. Save file in /Pending_Approval
17. Log action
18. Notify human

ELSE:
19. Execute action
20. Save to /Done
21. Log completion

---

# SECTION 5 — LOGGING SYSTEM

Every action must create:

{
timestamp,
task_id,
agent_name,
priority,
risk_level,
approval_status,
execution_status
}

File name:
logs/YYYY-MM-DD.txt

Logs must be readable for judges.

---

# SECTION 6 — HACKATHON DAY EXECUTION PLAN

### PHASE 1 — Presentation (2 minutes)

Explain:
- Problem
- Governance approach
- Constitution
- Multi-agent architecture

### PHASE 2 — Live Demo (5–7 minutes)

1. Run python main.py
2. Enter:
   "Client invoice overdue. Send reminder."

System must:
- Classify P2
- Detect financial category
- Mark medium/high risk
- Require approval
- Move to /Pending_Approval

3. Manually move file to /Approved
4. System executes simulated send
5. Log completion

### PHASE 3 — Intelligence Demo

Trigger CEO Briefing generation.

Show:
- Summary
- Risk insights
- Strategic suggestions

---

# SECTION 7 — ERROR CONTROL

If:
API fails → retry once
Timeout → retry max 3
Invalid key → stop execution
Agent failure → log and continue safe mode

System must never crash silently.

---

# SECTION 8 — DEMO MODE RULES

External integrations simulated:
- Email send = print + log
- Payment = simulated confirmation
- WhatsApp = simulated detection

Explain clearly to judges:
"This is a simulation layer. Architecture supports real integration."

---

# SECTION 9 — JUDGE IMPRESSION STRATEGY

Focus on:

✔ Governance
✔ Risk control
✔ Approval workflow
✔ Logging transparency
✔ Structured multi-agent design
✔ Executive intelligence

Do NOT focus on:
UI
Fancy design
External API integrations

---

# SECTION 10 — AFTER DEMO

End with:

"This is not an assistant.
This is a governed Digital Employee with accountability,
traceability, and executive awareness."

---

# END OF MASTER SPECIFICATION
```

## Response snapshot

Created a comprehensive specification for the Personal AI Employee feature with the following key components:

1. User Scenarios & Testing - Defined 4 user stories with priorities (P1-P2) covering task classification, multi-agent processing, executive intelligence, and file-based task management
2. Functional Requirements - Created 10 specific requirements (FR-001 to FR-010) covering task classification, risk assessment, approval workflows, logging, and multi-agent architecture
3. Key Entities - Identified 5 core entities (Task, Agent, Folder, Log Entry, Executive Briefing)
4. Success Criteria - Established 5 measurable outcomes (SC-001 to SC-005) focusing on response time, accuracy, completeness, and architectural clarity

Also created a quality checklist that validates all requirements are met. The specification follows the governance model outlined in the SP.Constitution and implements a multi-agent architecture for structured decision-making.

## Outcome

- ✅ Impact: Created comprehensive feature specification for AI Employee with governance and multi-agent architecture
- 🧪 Tests: none
- 📁 Files: Created specs/1-ai-employee-governance/spec.md and specs/1-ai-employee-governance/checklists/requirements.md
- 🔁 Next prompts: Ready for planning phase with /sp.plan
- 🧠 Reflection: The specification successfully captures the governance requirements while defining a clear multi-agent architecture

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementation planning