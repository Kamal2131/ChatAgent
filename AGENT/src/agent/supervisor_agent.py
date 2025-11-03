from typing import Dict, Any, Optional

class SupervisorAgent:
    """Orchestrate conversation and coordinate sub-agents"""
    
    def __init__(self, llm_service, workflows: Dict[str, Dict[str, Any]]):
        self.llm_service = llm_service
        self.workflows = workflows
    
    def handle_message(self, user_input: str, session: Dict[str, Any]) -> Dict[str, Any]:
        """Main orchestration logic with interruption handling"""
        
        # REASONING: Think before acting
        reasoning = self._reason_about_input(user_input, session)
        
        # Check if user is asking a question during workflow
        if session.get("workflow_name"):
            intent_type, confidence = self._classify_intent_with_confidence(user_input)
            
            # User asking question/help during workflow - pause and answer
            if intent_type in ["greeting", "help", "question"]:
                response = self._handle_interruption(user_input, intent_type, session)
                # SELF-CORRECTION: Validate response quality
                response = self._validate_and_correct(response, user_input, session)
                return {
                    "type": "interrupt",
                    "response": response,
                    "resume_workflow": True,
                    "confidence": confidence,
                    "reasoning": reasoning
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
            
            # Check if user wants to switch to a different workflow
            if self._looks_like_command(user_input) or intent_type == "switch_workflow":
                new_workflow = self._detect_workflow(user_input)
                
                # Specific workflow detected
                if new_workflow and new_workflow != session["workflow_name"]:
                    # LOW CONFIDENCE: Ask for confirmation
                    if confidence < 0.7:
                        return {
                            "type": "clarify",
                            "response": f"Just to confirm - do you want to switch from {session['workflow_name']} to {new_workflow}? (yes/no)",
                            "pending_action": {"type": "switch_workflow", "workflow_name": new_workflow}
                        }
                    return {
                        "type": "switch_workflow",
                        "workflow_name": new_workflow,
                        "response": f"Switching to {new_workflow.lower()}. I'll ask you a few questions.",
                        "confidence": confidence
                    }
                
                # No specific workflow detected but user wants to switch
                elif intent_type == "switch_workflow" or self._looks_like_command(user_input):
                    return {
                        "type": "cancel_and_show_options",
                        "response": self._generate_clarification()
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
            # PROACTIVE SUGGESTION: Provide context
            suggestion = self._generate_proactive_suggestion(workflow_name, "start")
            return {
                "type": "start_workflow",
                "workflow_name": workflow_name,
                "response": f"Great! Let's create {workflow_name.lower()}. I'll ask you a few questions.\n\n{suggestion}"
            }
        
        # Unknown intent
        return {
            "type": "unknown",
            "response": self._generate_clarification()
        }
    
    def _reason_about_input(self, user_input: str, session: Dict[str, Any]) -> str:
        """Think step-by-step about user input before acting"""
        workflow = session.get("workflow_name", "None")
        pending = session.get("pending_param", "None")
        collected = len(session.get("collected_params", {}))
        
        # Quick reasoning for common patterns
        if "?" in user_input or any(q in user_input.lower() for q in ["what", "why", "how"]):
            return f"User asking question about {pending if pending != 'None' else 'workflow'}. Should pause and explain."
        if workflow != "None" and any(w in user_input.lower() for w in ["cancel", "stop", "quit"]):
            return f"User wants to cancel {workflow}. Should confirm and clear session."
        if workflow != "None" and pending != "None":
            return f"User answering {pending} for {workflow}. Should validate and continue."
        if workflow == "None" and any(v in user_input.lower() for v in ["create", "make", "start"]):
            return "User wants to start new workflow. Should detect and initiate."
        return "Processing user input normally."
    
    def _classify_intent_with_confidence(self, user_input: str) -> tuple[str, float]:
        """Classify user intent using LLM with confidence score"""
        lower_input = user_input.lower().strip()
        
        # Quick keyword checks for high-confidence cases only
        if "?" in user_input:
            return "question", 0.98
        if lower_input in ["hi", "hello", "hey"]:
            return "greeting", 0.95
        if lower_input in ["cancel", "stop", "quit", "exit"]:
            return "cancel", 0.95
        if lower_input in ["back", "go back"]:
            return "go_back", 0.95
        if lower_input in ["skip", "pass", "next", "none"]:
            return "answer", 0.95  # Skip is an answer, not a command
        
        # Use LLM for nuanced intent classification
        prompt = f"""Classify user intent during an active workflow.

User input: "{user_input}"

Intent categories:
1. question - User asking for help/explanation (e.g., "what is this?", "explain policy")
2. go_back - User wants previous question (e.g., "go back", "previous")
3. change_param - User wants to change a SPECIFIC parameter value (e.g., "change state", "modify the city")
4. cancel - User wants to cancel workflow (e.g., "cancel", "never mind", "stop")
5. switch_workflow - User wants to switch to a DIFFERENT workflow entirely (e.g., "change workflow", "switch workflow", "do another workflow", "different workflow", "let's do something else")
6. show_options - User wants to see options again (e.g., "show options")
7. answer - User providing answer to current question

IMPORTANT:
- "change workflow" = switch_workflow (changing the entire workflow)
- "change state" = change_param (changing a parameter value)
- "i want to change the workflow" = switch_workflow
- "i want to change state" = change_param

Respond with ONLY: intent_name|confidence
Example: "switch_workflow|0.9"

Be precise about switch_workflow vs change_param."""
        
        try:
            result = self.llm_service.generate(prompt).strip()
            if "|" in result:
                intent, conf_str = result.split("|", 1)
                confidence = float(conf_str)
                return intent.strip(), min(max(confidence, 0.0), 1.0)
        except:
            pass
        
        # Fallback to keyword-based for safety
        if any(b in lower_input for b in ["back", "previous", "undo"]):
            return "go_back", 0.9
        
        # Check for workflow switch phrases (expanded)
        switch_indicators = [
            "switch workflow", "change workflow", "different workflow", "another workflow",
            "do another", "do something else", "something different", "another thing",
            "switch to", "change to"
        ]
        if any(phrase in lower_input for phrase in switch_indicators):
            return "switch_workflow", 0.85
        
        # Check for parameter change (only if no workflow switch detected)
        if any(c in lower_input for c in ["change", "modify", "edit"]) and len(lower_input.split()) <= 4:
            return "change_param", 0.85
        
        if any(c in lower_input for c in ["cancel", "stop", "quit", "forget", "never mind"]):
            return "cancel", 0.9
        if any(q in lower_input for q in ["what", "why", "how", "explain", "help"]):
            return "question", 0.85
        
        # Default: answering parameter
        confidence = 0.7 if len(lower_input.split()) <= 3 else 0.6
        return "answer", confidence
    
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
        """Check if input looks like a workflow command"""
        lower_input = user_input.lower().strip()
        
        # Quick keyword check for obvious commands
        if any(verb in lower_input for verb in ["create", "make", "start", "show", "list", "view"]):
            return True
        
        # Check for workflow switch/resume phrases
        switch_phrases = [
            "switch", "change workflow", "different workflow", "another workflow",
            "do another", "do something else", "something different", "another thing",
            "want to do", "let's do", "lets do",
            "continue with", "resume", "back to", "return to"  # Resume phrases
        ]
        if any(phrase in lower_input for phrase in switch_phrases):
            return True
        
        return False
    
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
        """Ask for clarification with workflow suggestions"""
        # Get first 5 workflows
        workflow_examples = list(self.workflows.keys())[:5]
        examples = "\n".join([f"• \"{name}\"" for name in workflow_examples])
        
        return f"""I'm not sure what you'd like to do. 

Try one of these:
{examples}

Or say 'help' to see all options."""
    
    def _validate_and_correct(self, response: str, user_input: str, session: Dict[str, Any]) -> str:
        """Self-correction: Validate response quality and fix if needed"""
        # Check if response is too short or generic
        if len(response.strip()) < 20:
            return response + "\n\nLet me know if you need more details!"
        
        # Check if response actually addresses the question
        question_words = ["what", "why", "how", "which", "when", "where"]
        has_question_word = any(q in user_input.lower() for q in question_words)
        
        if has_question_word and "?" not in response and len(response) < 50:
            # Response might be incomplete
            pending = session.get("pending_param", "")
            if pending:
                return response + f"\n\nThis helps you choose the right {pending}. Need more clarification?"
        
        return response
    
    def _generate_proactive_suggestion(self, workflow_name: str, stage: str) -> str:
        """Generate helpful suggestions based on context"""
        if stage == "start":
            return "💡 **Tip**: You can say 'skip' for optional fields, 'go back' to change previous answers, or 'cancel' anytime."
        elif stage == "complete":
            # Get other available workflows
            other_workflows = [w for w in self.workflows.keys() if w != workflow_name]
            if other_workflows:
                suggestions = ", ".join(other_workflows[:3])
                return f"\n\n💡 **What's next?**\n• Create another {workflow_name}\n• Try: {suggestions}\n• Say 'help' to see all options"
        return ""
    
    def format_response(self, api_response: Dict[str, Any], workflow_name: str) -> str:
        """Format API response for user with proper structure"""
        # Add proactive suggestion after success
        suggestion = self._generate_proactive_suggestion(workflow_name, "complete")
        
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
        
        formatted = self.llm_service.generate(prompt)
        return formatted + suggestion
