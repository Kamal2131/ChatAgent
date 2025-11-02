# Dynamic AI Agent System

100% JSON-driven conversational AI agent that executes any API workflow without hardcoding.

## Quick Start

### 1. Install Dependencies
```bash
cd AGENT
pip install -r requirements.txt
```

### 2. Configure Environment
Create `.env` file in AGENT folder:
```bash
OPENAI_API_KEY=your_openai_key_here
LLM_TYPE=openai
```

### 3. Start Agent Server
```bash
python src/main.py
```
Agent runs on: `http://localhost:8001`

### 4. Open Chat UI
Open browser: `http://localhost:8001`

### 5. Start Backend API (Optional)
```bash
cd API
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

## How It Works

### 1. Add Workflow JSON
Drop JSON file in `AGENT/config/workflows/`:
```json
{
  "api_name": "Create Order",
  "base_url": "http://localhost:8000/api/v1",
  "endpoint": "/orders",
  "method": "POST",
  "parameters": {
    "country": {
      "type": "string",
      "required": true,
      "api_call": "/countries",
      "response_field": "data[].name"
    }
  }
}
```

### 2. Agent Auto-Detects
Agent loads workflow automatically on startup.

### 3. User Interacts
```
User: create order
Agent: Select Country:
       1. India
       2. USA
User: 1
Agent: ✅ Order created!
```

## Features

### Core
- ✅ 100% JSON-driven (zero hardcoding)
- ✅ Dynamic parameter collection
- ✅ Dependent API calls (state → policy → plan)
- ✅ All HTTP methods (GET, POST, PUT, DELETE)
- ✅ Multiple API servers per workflow

### Conversation
- ✅ Natural language intent detection
- ✅ Context-aware responses
- ✅ Interruption handling (ask questions anytime)
- ✅ Go back to previous parameter
- ✅ Change any parameter
- ✅ Cancel workflow anytime
- ✅ Switch workflows mid-conversation

### Validation
- ✅ Input validation (dropdown, text, names)
- ✅ API health checks per workflow
- ✅ Graceful API failure handling
- ✅ Skip optional fields

## Usage Examples

### Create Workflow
```
User: create identifier
Agent: Configuration Name (optional):
User: skip
Agent: Select State:
       1. Gujarat
       2. Maharashtra
User: 1
Agent: ✅ Identifier created!
```

### Ask Questions
```
Agent: Select Policy:
User: what is policy?
Agent: Policy is the insurance plan type...
       Select Policy:
       1. Health
       2. Corporate
```

### Go Back
```
Agent: Select Plan:
User: go back
Agent: Select Policy:
```

### Change Parameter
```
Agent: First Name:
User: change state
Agent: Select State:
```

### Switch Workflow
```
Agent: Select Plan:
User: create order instead
Agent: Switching to create order...
```

### Health Check
```
User: health check
Agent: 🏥 System Health
       Total: 10
       ✅ Healthy: 8
       ⚠️ Degraded: 2
```

## API Endpoints

### Chat
```bash
POST /api/v1/agent/chat
{
  "user_id": "user123",
  "message": "create identifier"
}
```

### Health Check
```bash
GET /api/v1/agent/health
GET /api/v1/agent/health/{workflow_name}
```

### Clear Session
```bash
DELETE /api/v1/agent/session/{user_id}
```

## Project Structure

```
AGENT/
├── src/
│   ├── services/
│   │   ├── openai_service.py       # LLM integration
│   │   ├── api_tool_service.py     # HTTP client
│   │   ├── json_parser.py          # Workflow loader
│   │   └── health_check_service.py # API monitoring
│   ├── agent/
│   │   ├── supervisor_agent.py     # Orchestrator
│   │   ├── parameter_agent.py      # Parameter collector
│   │   ├── api_agent.py            # API executor
│   │   └── memory_manager.py       # Session state
│   └── main.py                     # FastAPI server
├── config/workflows/               # JSON workflows
├── react_chat_ui.html              # Web UI
└── .env                            # Configuration
```

## Adding New Workflow

1. Create JSON file in `config/workflows/`
2. Define API endpoint and parameters
3. Restart agent (auto-loads)
4. Start using: "create [workflow name]"

No code changes needed!

## Tech Stack

- Python 3.10+
- FastAPI
- OpenAI GPT-4
- LangGraph
- React (UI)
