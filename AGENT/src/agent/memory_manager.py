from typing import Dict, Any, Optional
from datetime import datetime

class ConversationMemory:
    """Manage conversation state per user"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
    
    def get_session(self, user_id: str) -> Dict[str, Any]:
        if user_id not in self.sessions:
            self.sessions[user_id] = {
                "workflow_name": None,
                "config": None,
                "collected_params": {},
                "pending_param": None,
                "options": None,
                "created_at": datetime.now(),
                "last_activity": datetime.now()
            }
        
        self.sessions[user_id]["last_activity"] = datetime.now()
        return self.sessions[user_id]
    
    def update_session(self, user_id: str, updates: Dict[str, Any]):
        session = self.get_session(user_id)
        session.update(updates)
    
    def go_back(self, user_id: str) -> bool:
        """Go back to previous parameter"""
        session = self.get_session(user_id)
        collected = session.get("collected_params", {})
        
        if collected:
            # Remove last collected parameter
            last_param = list(collected.keys())[-1]
            del collected[last_param]
            session["collected_params"] = collected
            session["pending_param"] = last_param
            return True
        return False
    
    def change_parameter(self, user_id: str, param_name: str) -> bool:
        """Change a specific parameter by name"""
        session = self.get_session(user_id)
        collected = session.get("collected_params", {})
        
        # Check if parameter exists
        if param_name in collected:
            del collected[param_name]
            session["pending_param"] = param_name
            session["options"] = None
            return True
        
        # Try fuzzy match
        for key in collected.keys():
            if param_name.lower() in key.lower():
                del collected[key]
                session["pending_param"] = key
                session["options"] = None
                return True
        
        return False
    
    def extract_param_name(self, user_input: str, config: dict) -> str:
        """Extract parameter name from user input like 'change state'"""
        lower_input = user_input.lower()
        parameters = config.get("parameters", {})
        
        # Try exact match
        for param_name in parameters.keys():
            if param_name.lower() in lower_input:
                return param_name
        
        # Try label match
        for param_name, param_cfg in parameters.items():
            label = param_cfg.get("label", "").lower()
            if label and label in lower_input:
                return param_name
        
        return None
    
    def clear_session(self, user_id: str):
        if user_id in self.sessions:
            self.sessions[user_id] = {
                "workflow_name": None,
                "config": None,
                "collected_params": {},
                "pending_param": None,
                "options": None,
                "created_at": self.sessions[user_id]["created_at"],
                "last_activity": datetime.now()
            }
    
    def delete_session(self, user_id: str):
        if user_id in self.sessions:
            del self.sessions[user_id]
    
    def get_collected_summary(self, user_id: str) -> str:
        """Get summary of collected parameters"""
        session = self.get_session(user_id)
        collected = session.get("collected_params", {})
        config = session.get("config", {})
        parameters = config.get("parameters", {})
        
        if not collected:
            return "No parameters collected yet."
        
        summary = "📝 Collected parameters:\n"
        for param_name, value in collected.items():
            label = parameters.get(param_name, {}).get("label", param_name)
            summary += f"  • {label}: {value}\n"
        
        return summary
