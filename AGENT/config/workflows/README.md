# Workflow Configuration Guide

## Overview

Each JSON file = One workflow. Agent auto-loads all workflows from this directory.

## Basic Structure

```json
{
  "api_name": "Workflow Name",
  "base_url": "http://api.example.com",
  "endpoint": "/resource",
  "method": "POST",
  "description": "What this workflow does",
  "parameters": {
    "field_name": {
      "type": "string",
      "required": true,
      "location": "body"
    }
  }
}
```

## Required Fields

- `api_name`: Display name
- `endpoint`: API endpoint path
- `method`: HTTP method (GET, POST, PUT, DELETE)
- `parameters`: Object of parameters

## Optional Fields

- `base_url`: API server URL (can be different per workflow)
- `description`: Workflow description

## Parameter Configuration

### Basic Text Input

```json
{
  "name": {
    "type": "string",
    "label": "Your Name",
    "required": true,
    "location": "body"
  }
}
```

### Optional Field with Default

```json
{
  "status": {
    "type": "string",
    "required": false,
    "default": "active",
    "location": "body"
  }
}
```

### Dropdown from API

```json
{
  "country": {
    "type": "string",
    "label": "Select Country",
    "required": true,
    "location": "body",
    "api_call": "/countries",
    "api_base_url": "http://localhost:8000/api/v1",
    "response_field": "data[].name"
  }
}
```

### Dependent Dropdown

```json
{
  "state": {
    "type": "string",
    "required": true,
    "api_call": "/states",
    "response_field": "data[].state_name"
  },
  "city": {
    "type": "string",
    "required": true,
    "depends_on": "state",
    "api_call": "/cities?state={state}",
    "response_field": "data[].city_name"
  }
}
```

### Multiple Dependencies

```json
{
  "plan": {
    "type": "string",
    "required": true,
    "depends_on": ["state", "policy"],
    "api_call": "/plans?state={state}&policy={policy}",
    "response_field": "data[].plan_name"
  }
}
```

### Query Parameter

```json
{
  "active": {
    "type": "boolean",
    "required": false,
    "location": "query"
  }
}
```

### Path Parameter

```json
{
  "id": {
    "type": "string",
    "required": true,
    "location": "path"
  }
}
```

## Parameter Fields

### Required
- `type`: Data type (string, integer, boolean)
- `required`: true/false
- `location`: body/query/path

### Optional
- `label`: Display label
- `description`: Help text
- `default`: Default value
- `api_call`: Endpoint to fetch options
- `api_base_url`: API server for this parameter
- `response_field`: JSON path to extract data
- `depends_on`: Parameter dependencies (string or array)

## Response Field Syntax

### Array of Objects
```json
"response_field": "data[].name"
```
Extracts: `["Item1", "Item2"]`

### Nested Object
```json
"response_field": "result.items[].id"
```

### Direct Array
```json
"response_field": "data"
```

## HTTP Methods

### GET
```json
{
  "method": "GET",
  "endpoint": "/users",
  "parameters": {
    "status": {
      "location": "query"
    }
  }
}
```

### POST
```json
{
  "method": "POST",
  "endpoint": "/users",
  "parameters": {
    "name": {
      "location": "body"
    }
  }
}
```

### PUT
```json
{
  "method": "PUT",
  "endpoint": "/users/{id}",
  "parameters": {
    "id": {
      "location": "path"
    },
    "name": {
      "location": "body"
    }
  }
}
```

### DELETE
```json
{
  "method": "DELETE",
  "endpoint": "/users/{id}",
  "parameters": {
    "id": {
      "location": "path"
    }
  }
}
```

## Examples

### Simple POST
```json
{
  "api_name": "Create User",
  "base_url": "http://localhost:8000/api/v1",
  "endpoint": "/users",
  "method": "POST",
  "parameters": {
    "name": {
      "type": "string",
      "required": true,
      "location": "body"
    },
    "email": {
      "type": "string",
      "required": true,
      "location": "body"
    }
  }
}
```

### GET with Filters
```json
{
  "api_name": "View Orders",
  "base_url": "http://localhost:8000/api/v1",
  "endpoint": "/orders",
  "method": "GET",
  "parameters": {
    "status": {
      "type": "string",
      "required": false,
      "location": "query"
    },
    "country": {
      "type": "string",
      "required": false,
      "location": "query",
      "api_call": "/countries",
      "response_field": "data[].name"
    }
  }
}
```

### Complex Workflow
```json
{
  "api_name": "Create Insurance",
  "base_url": "http://localhost:8000/api/v1",
  "endpoint": "/insurance",
  "method": "POST",
  "description": "Create insurance policy",
  "parameters": {
    "state": {
      "type": "string",
      "label": "Select State",
      "required": true,
      "location": "body",
      "api_call": "/states",
      "response_field": "data[].state_name"
    },
    "policy": {
      "type": "string",
      "label": "Select Policy",
      "required": true,
      "location": "body",
      "depends_on": "state",
      "api_call": "/policies?state={state}",
      "response_field": "data[].policy_name"
    },
    "plan": {
      "type": "string",
      "label": "Select Plan",
      "required": true,
      "location": "body",
      "depends_on": ["state", "policy"],
      "api_call": "/plans?state={state}&policy={policy}",
      "response_field": "data[].plan_name"
    },
    "applicant_name": {
      "type": "string",
      "label": "Applicant Name",
      "required": true,
      "location": "body"
    }
  }
}
```

## Tips

1. **File naming**: Use lowercase with underscores (e.g., `create_order.json`)
2. **API URLs**: Can be different for each workflow and parameter
3. **Dependencies**: Agent automatically resolves in correct order
4. **Validation**: Agent validates dropdown selections and name fields
5. **Testing**: Use health check to verify API endpoints

## Adding New Workflow

1. Create JSON file in this directory
2. Restart agent
3. Say: "create [workflow name]"

Done!
