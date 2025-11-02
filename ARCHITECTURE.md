# Agentic Chatbot Architecture

## 🎯 Core Concept

**Data-Driven Conversational API Flows**
- Each API endpoint = JSON schema
- Each schema = Conversational workflow
- LLM (GPT-4) drives the conversation
- LangGraph manages state & flow

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                        USER INPUT                            │
│              "I want to create an enrollment"                │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                   CHAT HELPER AGENT                          │
│  • Handles general chat (hi, help, what can you do)         │
│  • Provides guidance when no workflow matches               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              LANGGRAPH SUPERVISOR AGENT                      │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  State Machine:                                      │   │
│  │  1. analyze_intent → Extract action/entity          │   │
│  │  2. match_workflow → Find JSON schema (confidence)  │   │
│  │  3. validate_match → Confirm selection              │   │
│  └─────────────────────────────────────────────────────┘   │
│  Output: Workflow Name (e.g., "create_full_enrollment")     │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                  LOAD JSON SCHEMA                            │
│  {                                                           │
│    "api_name": "Create Full Enrollment",                    │
│    "endpoint": "/identifier/create",                        │
│    "method": "POST",                                        │
│    "parameters": {                                          │
│      "state": {                                             │
│        "type": "string",                                    │
│        "required": true,                                    │
│        "api_call": "/states",                              │
│        "response_field": "data[].state_name"               │
│      },                                                     │
│      "policy": {                                            │
│        "depends_on": "state",                              │
│        "api_call": "/policies?state={state}"               │
│      }                                                      │
│    }                                                        │
│  }                                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│           LANGGRAPH WORKFLOW EXECUTOR                        │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  State Machine:                                      │   │
│  │  1. collect_parameters → Iterative collection       │   │
│  │  2. execute_api → HTTP call with params             │   │
│  │  3. handle_error → Error management                 │   │
│  │                                                      │   │
│  │  Conditional Edges:                                  │   │
│  │  • Missing params → retry collection                │   │
│  │  • All params ready → execute API                   │   │
│  │  • API success → END                                │   │
│  │  • Error → handle_error → END                       │   │
│  └─────────────────────────────────────────────────────┘   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│          PARAMETER COLLECTOR UI AGENT                        │
│  For each parameter in JSON:                                │
│  ┌─────────────────────────────────────────────────────┐   │
│  │  1. Check dependencies (depends_on)                 │   │
│  │  2. If has api_call:                                │   │
│  │     • Fetch options from API                        │   │
│  │     • Present as dropdown/radio buttons             │   │
│  │     • User selects option                           │   │
│  │  3. If no api_call:                                 │   │
│  │     • Extract from user input (LLM)                 │   │
│  │     • Or ask user directly                          │   │
│  │  4. Repeat until all params collected               │   │
│  └─────────────────────────────────────────────────────┘   │
│                                                             │
│  Example Flow:                                              │
│  Agent: "What state would you like?"                        │
│  [Dropdown: Gujarat, Maharashtra, Delhi...]                │
│  User: Selects "Delhi"                                      │
│  Agent: "What policy would you like?"                       │
│  [Dropdown: Health Policy, Corporate Health]               │
│  User: Selects "Health Policy"                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              API EXECUTOR AGENT                              │
│  • Replace path params: {state} → "Delhi"                  │
│  • Separate query/body params by location                  │
│  • Execute HTTP method (GET/POST/PUT/DELETE)               │
│  • Return structured response                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│              RESPONSE GENERATOR                              │
│  • LLM formats API response                                 │
│  • Structured, human-readable output                        │
│  • Success/error handling                                   │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│                    USER OUTPUT                               │
│  ✅ Success!                                                │
│                                                             │
│  📋 Enrollment Details:                                     │
│    • ID: ENR123                                             │
│    • State: Delhi                                           │
│    • Policy: Health Policy                                  │
│    • Plan: Gold                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔑 Key Components

### 1. **JSON Schema = Conversation Blueprint**
```json
{
  "api_name": "Create Full Enrollment",
  "endpoint": "/identifier/create",
  "method": "POST",
  "parameters": {
    "state": {
      "type": "string",
      "required": true,
      "api_call": "/states",
      "response_field": "data[].state_name"
    },
    "policy": {
      "depends_on": "state",
      "api_call": "/policies?state={state}",
      "response_field": "classPlanList[].policy_name"
    }
  }
}
```

**This JSON defines:**
- What API to call
- What parameters needed
- How to collect each parameter
- Dependencies between parameters
- Where to fetch options from

### 2. **LLM (GPT-4) Roles**

**Role 1: Intent Analysis**
```
User: "I want to create an enrollment"
LLM: Analyzes → Action: create, Entity: enrollment
```

**Role 2: Workflow Matching**
```
LLM: Matches intent to JSON schema → "create_full_enrollment"
```

**Role 3: Parameter Extraction**
```
User: "Create enrollment for California"
LLM: Extracts → state: "California"
```

**Role 4: Option Matching**
```
User: "I'll take Gold"
LLM: Matches → "Gold Plan"
```

**Role 5: Response Generation**
```
API Response: {...}
LLM: Formats → Human-readable structured output
```

### 3. **LangGraph State Machines**

**Supervisor State Machine:**
```python
analyze_intent → match_workflow → validate_match → END
```

**Workflow Executor State Machine:**
```python
collect_parameters ⟲ (retry if missing)
    ↓
execute_api → END (success)
    ↓
handle_error → END (failure)
```

### 4. **Dynamic Parameter Collection**

**Cascading Dependencies:**
```
state (no dependency)
  ↓
policy (depends_on: state)
  ↓
plan (depends_on: [state, policy])
```

**Each parameter:**
1. Checks if dependencies collected
2. Fetches options from API (if api_call defined)
3. Presents to user (dropdown/text)
4. Collects response
5. Moves to next parameter

---

## 🎨 UI Layer

### Web Interface (Gradio)
- **Dropdown menus** for API-driven options
- **Text input** for custom values
- **Radio buttons** for single selection
- **Automatic switching** between input types

### Conversation Flow
```
User: "Create enrollment"
Agent: [Shows dropdown with states]
User: Selects "Delhi"
Agent: [Shows dropdown with policies for Delhi]
User: Selects "Health Policy"
Agent: [Shows dropdown with plans for Delhi + Health Policy]
User: Selects "Gold"
Agent: [Executes API] → Shows results
```

---

## 🚀 Key Features

### 1. **100% Data-Driven**
- Add new workflow = Drop JSON file
- No code changes needed
- Schema defines conversation

### 2. **Intelligent Routing**
- LLM understands user intent
- Matches to appropriate workflow
- Confidence scoring

### 3. **Dynamic Dependencies**
- Parameters can depend on others
- Cascading API calls
- Smart resolution order

### 4. **Conversational UX**
- Natural language input
- LLM matches responses to options
- Helpful guidance

### 5. **State Management**
- LangGraph tracks conversation state
- Handles retries and errors
- Maintains context

### 6. **Observability**
- LangSmith tracing (optional)
- Full workflow visibility
- Debug capabilities

---

## 📊 Data Flow Example

### User Request: "Create enrollment for California"

**Step 1: Intent Analysis**
```
Input: "Create enrollment for California"
LLM: Action=create, Entity=enrollment, Param=California
```

**Step 2: Workflow Selection**
```
Matched: create_full_enrollment.json
Confidence: 100%
```

**Step 3: Load Schema**
```json
{
  "parameters": {
    "state": {...},
    "policy": {"depends_on": "state"},
    "plan": {"depends_on": ["state", "policy"]}
  }
}
```

**Step 4: Parameter Collection**
```
Iteration 1:
  - state: Extract "California" from input ✓
  - policy: Depends on state → Fetch from /policies?state=California
  - Agent: "What policy?" [Dropdown: Gold, Silver, Bronze]
  
Iteration 2:
  - User selects: "Gold"
  - plan: Depends on state+policy → Fetch from /plans?state=California&policy=Gold
  - Agent: "What plan?" [Dropdown: Premium, Standard]
  
Iteration 3:
  - User selects: "Premium"
  - All params collected ✓
```

**Step 5: API Execution**
```
POST /identifier/create
{
  "state": "California",
  "policy": "Gold",
  "plan": "Premium"
}
```

**Step 6: Response**
```
✅ Success!

📋 Enrollment Details:
  • ID: ENR123
  • State: California
  • Policy: Gold
  • Plan: Premium
```

---

## 🎯 Benefits

### For Developers:
- ✅ No hardcoding workflows
- ✅ JSON-driven configuration
- ✅ Easy to add new APIs
- ✅ Maintainable architecture

### For Users:
- ✅ Natural conversation
- ✅ Guided parameter collection
- ✅ Clear options (dropdowns)
- ✅ Helpful error messages

### For Business:
- ✅ Rapid workflow deployment
- ✅ Scalable architecture
- ✅ Reduced development time
- ✅ Flexible integration

---

## 🔧 Technology Stack

- **LLM**: OpenAI GPT-4 (or Azure OpenAI)
- **Workflow Engine**: LangGraph (state machines)
- **Framework**: LangChain (LLM orchestration)
- **Backend**: FastAPI (REST APIs)
- **Frontend**: Gradio (web UI)
- **Observability**: LangSmith (optional)

---

## 📝 Summary

You've built a **production-ready agentic chatbot** where:

1. **JSON schemas** define API workflows as conversations
2. **LLM (GPT-4)** drives intelligent routing and parameter extraction
3. **LangGraph** manages state and conversation flow
4. **Dynamic UI** adapts to schema (dropdowns, text inputs)
5. **Zero hardcoding** - everything driven by JSON configuration

This is a **scalable, maintainable, and user-friendly** approach to building conversational API interfaces! 🎉
