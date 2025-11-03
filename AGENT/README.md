# AI Agent System

Conversational AI agent that executes API workflows from JSON configuration.

## Installation

```bash
pip install -r requirements.txt
```

## Configuration

Create `.env` file:
```
OPENAI_API_KEY=your_key_here
LLM_TYPE=openai
```

## Run

```bash
python src/main.py
```

Server: `http://localhost:8001`
UI: `http://localhost:8001`

## Usage

### Chat Commands

**Start Workflow:**
```
create identifier
create order
view states
```

**During Workflow:**
```
skip          # Skip optional field
back          # Go to previous question
cancel        # Cancel workflow
change state  # Change specific parameter
help          # Get help
```

**System:**
```
health check  # Check API status
help          # Show available workflows
```

## Workflow JSON Format

```json
{
  "api_name": "Create Order",
  "base_url": "http://localhost:8000/api/v1",
  "endpoint": "/orders",
  "method": "POST",
  "description": "Create a new order",
  "parameters": {
    "country": {
      "type": "string",
      "label": "Select Country",
      "required": true,
      "location": "body",
      "api_call": "/countries",
      "api_base_url": "http://localhost:8000/api/v1",
      "response_field": "data[].name"
    },
    "city": {
      "type": "string",
      "label": "Select City",
      "required": true,
      "location": "body",
      "depends_on": "country",
      "api_call": "/cities?country={country}",
      "response_field": "data[].name"
    }
  }
}
```

## Parameter Types

### Dropdown (with API)
```json
{
  "state": {
    "type": "string",
    "required": true,
    "api_call": "/states",
    "response_field": "data[].state_name"
  }
}
```

### Text Input
```json
{
  "name": {
    "type": "string",
    "required": true,
    "location": "body"
  }
}
```

### Optional Field
```json
{
  "description": {
    "type": "string",
    "required": false,
    "default": null
  }
}
```

### Dependent Field
```json
{
  "policy": {
    "type": "string",
    "required": true,
    "depends_on": "state",
    "api_call": "/policies?state={state}"
  }
}
```

## API Endpoints

### Chat
```
POST /api/v1/agent/chat
Body: {"user_id": "user123", "message": "create order"}
```

### Health Check
```
GET /api/v1/agent/health
GET /api/v1/agent/health/create-order
```

### Clear Session
```
DELETE /api/v1/agent/session/{user_id}
```

## Adding Workflows

1. Create JSON file in `config/workflows/`
2. Restart agent
3. Use: "create [workflow name]"

## Architecture

```
src/
├── services/
│   ├── openai_service.py       # LLM calls
│   ├── api_tool_service.py     # HTTP requests
│   ├── json_parser.py          # Load workflows
│   └── health_check_service.py # Monitor APIs
├── agent/
│   ├── supervisor_agent.py     # Orchestrate
│   ├── parameter_agent.py      # Collect params
│   ├── api_agent.py            # Execute APIs
│   └── memory_manager.py       # Manage state
└── main.py                     # FastAPI server
```

## Features

### Core
- Zero hardcoding
- Dynamic parameter collection
- Dependent API calls
- Input validation
- Error handling
- Health monitoring
- Session management

### 🆕 Agentic Intelligence (NEW!)
- **Reasoning**: Agent thinks before acting
- **Confidence Scoring**: Knows when uncertain, asks for confirmation
- **Proactive Suggestions**: Guides users with helpful tips
- **Self-Correction**: Validates and improves own responses

👉 **See**: `QUICK_START_IMPROVEMENTS.md` for examples
👉 **Details**: `IMPROVEMENTS_IMPLEMENTED.md` for technical info
