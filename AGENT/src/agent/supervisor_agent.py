from typing import Dict, Any, Optional

class SupervisorAgent:
    """Orchestrate conversation and coordinate sub-agents"""
    
    def __init__(self, llm_service, workflows: Dict[str, Dict[str, Any]]):
        self.llm_service = llm_service
        self.workflows = workflows
    
    def handle_message(self, user_input: str, session: Dict[str, Any]) -> Dict[str, Any]:
        """Main orchestration logic with interruption handling"""
        
        # Check if user is asking a question during workflow
        if session.get("workflow_name"):
            intent_type = self._classify_intent(user_input)
            
            # User asking question/help during workflow - pause and answer
            if intent_type in ["greeting", "help", "question"]:
                return {
                    "type": "interrupt",
                    "response": self._handle_interruption(user_input, intent_type, session),
                    "resume_workflow": True
                }
            
            # User wants to go back
            if intent_type == "go_back":
                return {
                    "type": "go_back",
                    "response": "Going back to previous question."
                }
            
            # User wants to change a specific parameter
            if intent_type == "change_param":
                return {
                    "type": "change_param",
                    "user_input": user_input
                }
            
            # User wants to cancel/restart
            if intent_type == "cancel":
                return {
                    "type": "cancel_workflow",
                    "response": "Workflow cancelled. What would you like to do next?"
                }
            
            # Show collected parameters
            if intent_type == "show_collected":
                return {
                    "type": "show_collected"
                }
            
            # Show options if user asks
            if intent_type == "show_options":
                return {
                    "type": "show_options",
                    "response": "Let me fetch the available options for you."
                }
            
            # Check if user wants to switch to a different workflow (only if starts with action verb)
            if self._looks_like_command(user_input):
                new_workflow = self._detect_workflow(user_input)
                if new_workflow and new_workflow != session["workflow_name"]:
                    return {
                        "type": "switch_workflow",
                        "workflow_name": new_workflow,
                        "response": f"Switching to {new_workflow.lower()}. I'll ask you a few questions."
                    }
            
            # Continue with parameter collection
            return {
                "type": "continue_workflow",
                "workflow_name": session["workflow_name"]
            }
        
        # No active workflow - handle normally
        if self._is_greeting(user_input):
            return {
                "type": "greeting",
                "response": self._generate_greeting()
            }
        
        if self._is_help_request(user_input):
            return {
                "type": "help",
                "response": self._generate_help()
            }
        
        # Health check request
        if "health" in user_input.lower() and ("check" in user_input.lower() or "status" in user_input.lower()):
            return {
                "type": "health_check"
            }
        
        # Detect new workflow intent
        workflow_name = self._detect_workflow(user_input)
        if workflow_name:
            return {
                "type": "start_workflow",
                "workflow_name": workflow_name,
                "response": f"Great! Let's create {workflow_name.lower()}. I'll ask you a few questions."
            }
        
        # Unknown intent
        return {
            "type": "unknown",
            "response": self._generate_clarification()
        }
    
    def _classify_intent(self, user_input: str) -> str:
        """Classify user intent during workflow"""
        lower_input = user_input.lower().strip()
        
        # Check for go back commands
        if any(b in lower_input for b in ["go back", "back", "previous", "undo"]):
            return "go_back"
        
        # Check for change parameter commands
        if any(c in lower_input for c in ["change", "modify", "update", "edit"]):
            return "change_param"
        
        # Check for cancel commands (expanded)
        cancel_phrases = [
            "cancel", "stop", "quit", "exit", "restart",
            "don't want", "dont want", "not now", "another time",
            "never mind", "nevermind", "forget it",
            "discard", "abort", "end this", "start over"
        ]
        if any(c in lower_input for c in cancel_phrases):
            return "cancel"
        
        # Check for greetings (only if short and not part of question)
        if any(g in lower_input for g in ["hi", "hello", "hey"]) and len(lower_input.split()) <= 3 and "?" not in user_input:
            return "greeting"
        
        # Check for questions - expanded detection
        question_starters = ["what", "which", "how", "why", "where", "when", "who", "can you", "could you"]
        words = lower_input.split()
        
        # Starts with question word
        if words and words[0] in question_starters:
            return "question"
        
        # Contains question mark
        if "?" in user_input:
            return "question"
        
        # Question patterns
        question_patterns = [
            "what is", "what are", "what's", "whats",
            "which is", "which are",
            "tell me about", "explain",
            "i don't understand", "i dont understand",
            "not sure", "confused",
            "is this calling", "does this call", "api call",
            "help me", "help with", "understand"
        ]
        if any(pattern in lower_input for pattern in question_patterns):
            return "question"
        
        # Help request (any mention of help)
        if "help" in lower_input:
            return "question"
        
        # Show options request
        if any(phrase in lower_input for phrase in ["show option", "see option", "what option", "available option"]):
            return "show_options"
        
        # Health check request
        if any(phrase in lower_input for phrase in ["health check", "system status", "check health"]):
            return "health_check"
        
        return "answer"
    
    def _handle_interruption(self, user_input: str, intent_type: str, session: Dict[str, Any]) -> str:
        """Handle user interruption during workflow with context"""
        if intent_type == "greeting":
            return "Hello! I'm still here helping you. Let's continue where we left off."
        
        if intent_type == "question":
            # Get current workflow context
            workflow_name = session.get("workflow_name", "")
            pending_param = session.get("pending_param", "")
            collected_params = session.get("collected_params", {})
            config = session.get("config", {})
            options = session.get("options", [])
            
            # Get parameter details
            param_config = config.get("parameters", {}).get(pending_param, {})
            param_label = param_config.get("label", pending_param)
            
            # Special handling for API-related questions
            has_api_call = param_config.get("api_call")
            depends_on = param_config.get("depends_on")
            
            if "api" in user_input.lower() or "calling" in user_input.lower():
                if has_api_call:
                    if depends_on:
                        deps = [depends_on] if isinstance(depends_on, str) else depends_on
                        if options:
                            return f"Yes! Options were automatically loaded from API based on {', '.join(deps)}. You can see them above."
                        return f"Yes, this field calls an API to fetch available options based on {', '.join(deps)}. Say 'show options' to see them."
                    return "Yes, this field calls an API to fetch available options. Say 'show options' to see them."
                else:
                    return "No, this field doesn't call an API. You can enter any value directly."
            
            # Build options context
            options_text = "No predefined options - enter any value"
            if options:
                options_text = f"Available options: {', '.join([opt['label'] for opt in options[:5]])}"
                if len(options) > 5:
                    options_text += f" (and {len(options)-5} more)"
            elif has_api_call:
                if depends_on:
                    deps = [depends_on] if isinstance(depends_on, str) else depends_on
                    options_text = f"Options loaded from API based on: {', '.join(deps)}"
                else:
                    options_text = "Options loaded from API"
            
            prompt = f"""User asked: "{user_input}"

Context:
- Current field: {param_label}
- Type: {param_config.get('type', 'string')}
- Required: {'Yes' if param_config.get('required') else 'No (optional)'}
- {options_text}
- Already collected: {', '.join(collected_params.keys()) if collected_params else 'None yet'}

Provide a clear, concise answer (1-2 sentences) explaining:
1. What this field is for
2. What value/format is expected
3. If API-based options, mention they are automatically loaded
4. If optional, mention they can skip by pressing Enter

Be helpful and direct."""
            
            return self.llm_service.generate(prompt)
        
        return "I'm here to help! Let's continue with the workflow."
    
    def _is_greeting(self, user_input: str) -> bool:
        greetings = ["hi", "hello", "hey", "good morning", "good afternoon"]
        return any(g in user_input.lower() for g in greetings)
    
    def _is_help_request(self, user_input: str) -> bool:
        help_keywords = ["help", "what can you do", "how does this work", "capabilities"]
        return any(kw in user_input.lower() for kw in help_keywords)
    
    def _looks_like_command(self, user_input: str) -> bool:
        """Check if input looks like a command (not just an answer)"""
        lower_input = user_input.lower().strip()
        action_verbs = ["create", "make", "start", "begin", "show", "get", "list", "view", "i want", "i need"]
        return any(lower_input.startswith(verb) or f" {verb}" in lower_input for verb in action_verbs)
    
    def _detect_workflow(self, user_input: str) -> Optional[str]:
        """Detect workflow from user input"""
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
    
    def _generate_greeting(self) -> str:
        """Generate friendly greeting"""
        workflows = "\n".join([f"• {name}" for name in list(self.workflows.keys())[:5]])
        
        return f"""👋 Hello! I'm your AI assistant.

I can help you with:
{workflows}

What would you like to do?"""
    
    def _generate_help(self) -> str:
        """Generate help message"""
        workflows = "\n".join([
            f"• **{name}**: {cfg.get('description', 'N/A')}"
            for name, cfg in list(self.workflows.items())[:8]
        ])
        
        return f"""🤖 I can help you with these workflows:

{workflows}

Just tell me what you'd like to do, and I'll guide you through it!

Examples:
- "Create an identifier"
- "Show me states"
- "Create an order"
"""
    
    def _generate_clarification(self) -> str:
        """Ask for clarification"""
        return """I'm not sure what you'd like to do. 

Try saying:
• "Create an identifier"
• "Show me available states"
• "Help" to see all options"""
    
    def format_response(self, api_response: Dict[str, Any], workflow_name: str) -> str:
        """Format API response for user with proper structure"""
        prompt = f"""Format this API response in a user-friendly way.

Workflow: {workflow_name}
API Response: {api_response}

Rules:
1. Start with success emoji (✅) and clear title
2. Use bullet points (•) for lists
3. Use emojis for visual appeal
4. Keep it concise and scannable
5. Highlight important values
6. Use line breaks for readability

Example format:
✅ Success! Identifier Created

📋 Details:
• ID: ABC123
• State: Gujarat
• Status: Active

Be friendly and clear."""
        
        return self.llm_service.generate(prompt)
