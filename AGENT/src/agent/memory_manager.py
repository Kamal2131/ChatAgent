from typing import Dict, Any, Optional
from datetime import datetime

class ConversationMemory:
    """Manage conversation state per user"""
    
    def __init__(self):
        self.sessions: Dict[str, Dict[str, Any]] = {}
        self.workflow_stack: Dict[str, list] = {}  # Stack of saved workflows per user
    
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
    
    def save_current_workflow(self, user_id: str):
        """Save current workflow to stack before switching"""
        session = self.get_session(user_id)
        if session.get("workflow_name"):
            if user_id not in self.workflow_stack:
                self.workflow_stack[user_id] = []
            
            # Check if workflow already in stack (avoid duplicates)
            workflow_name = session["workflow_name"]
            for saved in self.workflow_stack[user_id]:
                if saved["workflow_name"].lower() == workflow_name.lower():
                    # Update existing instead of adding duplicate
                    saved.update({
                        "config": session["config"],
                        "collected_params": session["collected_params"].copy(),
                        "pending_param": session["pending_param"],
                        "options": session["options"],
                        "saved_at": datetime.now()
                    })
                    return
            
            # Save new workflow state
            saved_state = {
                "workflow_name": session["workflow_name"],
                "config": session["config"],
                "collected_params": session["collected_params"].copy(),
                "pending_param": session["pending_param"],
                "options": session["options"],
                "saved_at": datetime.now()
            }
            self.workflow_stack[user_id].append(saved_state)
    
    def resume_workflow(self, user_id: str, workflow_name: str) -> bool:
        """Resume a saved workflow from stack"""
        if user_id not in self.workflow_stack or not self.workflow_stack[user_id]:
            return False
        
        # Find workflow in stack (case-insensitive)
        for i, saved in enumerate(self.workflow_stack[user_id]):
            if saved["workflow_name"].lower() == workflow_name.lower():
                # Restore state
                self.sessions[user_id].update({
                    "workflow_name": saved["workflow_name"],
                    "config": saved["config"],
                    "collected_params": saved["collected_params"],
                    "pending_param": saved["pending_param"],
                    "options": saved["options"]
                })
                # Remove from stack
                self.workflow_stack[user_id].pop(i)
                return True
        return False
    
    def get_saved_workflows(self, user_id: str) -> list:
        """Get list of saved workflow names"""
        if user_id not in self.workflow_stack:
            return []
        return [w["workflow_name"] for w in self.workflow_stack[user_id]]
    
    def clear_session(self, user_id: str, save_current: bool = False):
        """Clear session, optionally saving current workflow"""
        if save_current:
            self.save_current_workflow(user_id)
        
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
        if user_id in self.workflow_stack:
            del self.workflow_stack[user_id]
    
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
