from typing import Dict, Any, List
from pathlib import Path
import json

class WorkflowParser:
    """Parse and validate workflow JSON schemas"""
    
    @staticmethod
    def load_workflow(file_path: str) -> Dict[str, Any]:
        with open(file_path, 'r') as f:
            return json.load(f)
    
    @staticmethod
    def load_all_workflows(directory: str) -> Dict[str, Dict[str, Any]]:
        workflows = {}
        workflow_dir = Path(directory)
        
        if not workflow_dir.exists():
            return workflows
        
        for json_file in workflow_dir.glob("*.json"):
            try:
                config = WorkflowParser.load_workflow(str(json_file))
                workflow_name = config.get("api_name", json_file.stem)
                workflows[workflow_name] = config
            except Exception as e:
                print(f"Error loading {json_file}: {e}")
        
        return workflows
    
    @staticmethod
    def validate_workflow(config: Dict[str, Any]) -> bool:
        required_fields = ["api_name", "endpoint", "method"]
        return all(field in config for field in required_fields)
    
    @staticmethod
    def get_required_params(config: Dict[str, Any]) -> List[str]:
        parameters = config.get("parameters", {})
        return [name for name, cfg in parameters.items() if cfg.get("required", False)]
