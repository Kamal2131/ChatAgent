from typing import Dict, Any, List, Optional

class WorkflowAgent:
    """Main workflow orchestration agent"""
    
    def __init__(self, llm_service, workflows: Dict[str, Dict[str, Any]]):
        self.llm_service = llm_service
        self.workflows = workflows
    
    def detect_intent(self, user_input: str) -> Optional[str]:
        """Detect user intent and match to workflow"""
        workflow_list = "\n".join([
            f"- {name}: {cfg.get('description', '')}"
            for name, cfg in self.workflows.items()
        ])
        
        prompt = f"""Match user request to workflow.

User: "{user_input}"

Workflows:
{workflow_list}

Return ONLY the exact workflow name or "NONE"."""
        
        result = self.llm_service.generate(prompt).strip()
        
        for workflow_name in self.workflows.keys():
            if workflow_name.lower() in result.lower():
                return workflow_name
        
        return None
    
    def generate_response(self, api_response: Dict[str, Any], workflow_name: str) -> str:
        """Format API response for user"""
        prompt = f"""Format this API response clearly.

Workflow: {workflow_name}
Response: {api_response}

Use emojis and structure. Be concise."""
        
        return self.llm_service.generate(prompt)
