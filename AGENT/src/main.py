import os
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import new modular services
from services.openai_service import LLMServiceFactory
from services.api_tool_service import APIToolService
from services.json_parser import WorkflowParser
from services.health_check_service import HealthCheckService
from agent.memory_manager import ConversationMemory
from agent.supervisor_agent import SupervisorAgent
from agent.parameter_agent import ParameterAgent
from agent.api_agent import APIAgent

load_dotenv()

app = FastAPI(title="AI Agent Chat Server")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    workflow: str = None

class AgentSystem:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            CONFIG_DIR = os.path.join(Path(__file__).parent.parent, "config", "workflows")
            BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
            LLM_TYPE = os.getenv("LLM_TYPE", "openai")
            
            # Initialize services
            llm_service = LLMServiceFactory.create(LLM_TYPE)
            api_service = APIToolService(base_url=BASE_URL)
            memory = ConversationMemory()
            
            # Load workflows
            workflows = WorkflowParser.load_all_workflows(CONFIG_DIR)
            print(f"📚 Loaded {len(workflows)} workflows")
            print("🏥 Health check service initialized")
            
            # Initialize agents
            supervisor = SupervisorAgent(llm_service, workflows)
            parameter_agent = ParameterAgent(llm_service, api_service)
            api_agent = APIAgent(api_service)
            health_check = HealthCheckService(api_service)
            
            cls._instance = {
                'supervisor': supervisor,
                'parameter_agent': parameter_agent,
                'api_agent': api_agent,
                'workflows': workflows,
                'memory': memory,
                'health_check': health_check
            }
        return cls._instance

@app.get("/", response_class=FileResponse)
async def serve_ui():
    html_path = Path(__file__).parent.parent / "react_chat_ui.html"
    if html_path.exists():
        return FileResponse(html_path)
    raise HTTPException(status_code=404, detail="UI not found")

@app.post("/api/v1/agent/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    try:
        system = AgentSystem.get_instance()
        session = system['memory'].get_session(request.user_id)
        
        # Supervisor orchestrates the conversation
        print(f"\n📨 User message: {request.message}")
        print(f"📊 Session state: workflow={session.get('workflow_name')}, pending={session.get('pending_param')}")
        
        decision = system['supervisor'].handle_message(request.message, session)
        print(f"🎯 Supervisor decision: {decision['type']}")
        
        # Handle clarification requests (low confidence)
        if decision["type"] == "clarify":
            print(f"❓ Low confidence - asking for clarification")
            system['memory'].update_session(request.user_id, {
                "pending_action": decision.get("pending_action")
            })
            return ChatResponse(
                response=decision["response"],
                workflow=session.get("workflow_name")
            )
        
        # Handle confirmation for pending action
        if session.get("pending_action"):
            if request.message.lower().strip() in ["yes", "y", "yeah", "yep", "sure", "ok", "okay"]:
                pending = session["pending_action"]
                system['memory'].update_session(request.user_id, {"pending_action": None})
                
                if pending["type"] == "switch_workflow":
                    workflow_name = pending["workflow_name"]
                    config = system['workflows'][workflow_name]
                    system['memory'].clear_session(request.user_id)
                    system['memory'].update_session(request.user_id, {
                        "workflow_name": workflow_name,
                        "config": config,
                        "collected_params": {}
                    })
                    result = system['parameter_agent'].get_next_question(config, {}, "", None, None)
                    if result["status"] == "need_input":
                        system['memory'].update_session(request.user_id, {
                            "pending_param": result["param_name"],
                            "options": result.get("options")
                        })
                        return ChatResponse(
                            response=f"✅ Switching to {workflow_name}...\n\n{result['question']}",
                            workflow=workflow_name
                        )
            else:
                system['memory'].update_session(request.user_id, {"pending_action": None})
                return ChatResponse(
                    response="No problem! Continuing with current workflow.",
                    workflow=session.get("workflow_name")
                )
        
        # Handle interruptions during workflow
        if decision["type"] == "interrupt":
            confidence = decision.get("confidence", 1.0)
            print(f"🔔 Interruption detected (confidence: {confidence:.2f}): {request.message}")
            print(f"📝 Response: {decision['response']}")
            
            # Answer question and ask the same question again
            pending_param = session.get("pending_param")
            options = session.get("options")
            
            # Get the current question to re-ask
            if pending_param and session.get("config"):
                param_config = session["config"].get("parameters", {}).get(pending_param, {})
                param_label = param_config.get("label", pending_param)
                required = "required" if param_config.get("required") else "optional"
                
                if options:
                    question = f"\n\n📋 **{param_label}** ({required})\n\n"
                    for i, opt in enumerate(options, 1):
                        question += f"  {i}. {opt['label']}\n"
                    question += f"\n➡️ Select 1-{len(options)} or type name"
                else:
                    question = f"\n\n❓ **{param_label}** ({required})"
                
                full_response = decision["response"] + question
                print(f"✅ Sending response with re-asked question")
                return ChatResponse(
                    response=full_response,
                    workflow=session.get("workflow_name")
                )
            
            return ChatResponse(
                response=decision["response"],
                workflow=session.get("workflow_name")
            )
        
        # Handle show options
        if decision["type"] == "show_options":
            pending_param = session.get("pending_param")
            if pending_param and session.get("config"):
                param_config = session["config"].get("parameters", {}).get(pending_param, {})
                
                # Try to fetch options if API call exists
                if param_config.get("api_call"):
                    param_agent = system['parameter_agent']
                    options = param_agent._fetch_options(param_config, session.get("collected_params", {}))
                    
                    if options:
                        question = f"📋 Available options for {param_config.get('label', pending_param)}:\n\n"
                        for i, opt in enumerate(options, 1):
                            question += f"{i}. {opt['label']}\n"
                        question += f"\nSelect 1-{len(options)} or type name:"
                        
                        system['memory'].update_session(request.user_id, {"options": options})
                        return ChatResponse(response=question, workflow=session["workflow_name"])
                    else:
                        return ChatResponse(
                            response="No options available. Please enter a value directly.",
                            workflow=session["workflow_name"]
                        )
                else:
                    return ChatResponse(
                        response="This field doesn't have predefined options. Please enter a value.",
                        workflow=session["workflow_name"]
                    )
        
        # Handle change parameter
        if decision["type"] == "change_param":
            param_name = system['memory'].extract_param_name(request.message, session.get("config", {}))
            
            if param_name and system['memory'].change_parameter(request.user_id, param_name):
                session = system['memory'].get_session(request.user_id)
                result = system['parameter_agent'].get_next_question(
                    session["config"],
                    session.get("collected_params", {}),
                    "",
                    session.get("pending_param"),
                    session.get("options")
                )
                
                if result["status"] == "need_input":
                    system['memory'].update_session(request.user_id, {
                        "pending_param": result["param_name"],
                        "options": result.get("options")
                    })
                    return ChatResponse(
                        response=f"✏️ Changing {param_name}...\n\n{result['question']}",
                        workflow=session["workflow_name"]
                    )
            
            summary = system['memory'].get_collected_summary(request.user_id)
            return ChatResponse(
                response=f"I couldn't find that parameter. {summary}\n\nSay 'change [parameter name]' to modify."
            )
        
        # Handle go back
        if decision["type"] == "go_back":
            if system['memory'].go_back(request.user_id):
                # Get the previous question
                session = system['memory'].get_session(request.user_id)
                result = system['parameter_agent'].get_next_question(
                    session["config"],
                    session.get("collected_params", {}),
                    "",
                    session.get("pending_param"),
                    session.get("options")
                )
                
                if result["status"] == "need_input":
                    system['memory'].update_session(request.user_id, {
                        "pending_param": result["param_name"],
                        "options": result.get("options")
                    })
                    return ChatResponse(
                        response=f"⬅️ Going back...\n\n{result['question']}",
                        workflow=session["workflow_name"]
                    )
            
            return ChatResponse(response="You're at the beginning. Can't go back further.")
        
        # Handle workflow cancellation
        if decision["type"] == "cancel_workflow":
            system['memory'].clear_session(request.user_id)
            return ChatResponse(response=decision["response"])
        
        # Handle cancel and show options (user wants to switch but didn't specify which)
        if decision["type"] == "cancel_and_show_options":
            system['memory'].clear_session(request.user_id)
            return ChatResponse(response=decision["response"])
        
        # Handle workflow switching (with confidence check already done in supervisor)
        if decision["type"] == "switch_workflow":
            workflow_name = decision["workflow_name"]
            confidence = decision.get("confidence", 1.0)
            print(f"🔄 Switching workflow (confidence: {confidence:.2f})")
            config = system['workflows'][workflow_name]
            
            # Check if resuming saved workflow
            if system['memory'].resume_workflow(request.user_id, workflow_name):
                print(f"📂 Resumed saved workflow: {workflow_name}")
                session = system['memory'].get_session(request.user_id)
                result = system['parameter_agent'].get_next_question(
                    session["config"],
                    session.get("collected_params", {}),
                    "",
                    session.get("pending_param"),
                    session.get("options")
                )
                if result["status"] == "need_input":
                    system['memory'].update_session(request.user_id, {
                        "pending_param": result["param_name"],
                        "options": result.get("options")
                    })
                    return ChatResponse(
                        response=f"📂 Resuming {workflow_name}...\n\n{result['question']}",
                        workflow=workflow_name
                    )
            
            # Save current workflow and start new one
            system['memory'].clear_session(request.user_id, save_current=True)
            system['memory'].update_session(request.user_id, {
                "workflow_name": workflow_name,
                "config": config,
                "collected_params": {}
            })
            
            result = system['parameter_agent'].get_next_question(config, {}, "", None, None)
            
            if result["status"] == "need_input":
                system['memory'].update_session(request.user_id, {
                    "pending_param": result["param_name"],
                    "options": result.get("options")
                })
                return ChatResponse(
                    response=f"{decision['response']}\n\n{result['question']}",
                    workflow=workflow_name
                )
        
        # Handle health check
        if decision["type"] == "health_check":
            report = system['health_check'].check_all_workflows(system['workflows'])
            response = f"🏥 System Health\n\nTotal: {report['total_workflows']}\n✅ Healthy: {report['healthy']}\n⚠️ Degraded: {report['degraded']}"
            return ChatResponse(response=response)
        
        # Handle different decision types
        if decision["type"] in ["greeting", "help", "unknown"]:
            return ChatResponse(response=decision["response"])
        
        # Continue existing workflow
        if decision["type"] == "continue_workflow":
            print(f"➡️ Forwarding to parameter agent")
            result = system['parameter_agent'].get_next_question(
                session["config"],
                session.get("collected_params", {}),
                request.message,
                session.get("pending_param"),
                session.get("options")
            )
            
            if result["status"] == "need_input":
                # Update collected params in session
                system['memory'].update_session(request.user_id, {
                    "pending_param": result["param_name"],
                    "options": result.get("options"),
                    "collected_params": session.get("collected_params", {})
                })
                return ChatResponse(response=result["question"], workflow=session["workflow_name"])
            
            # All params collected - execute API
            print(f"✅ All parameters collected: {result['params']}")
            api_result = system['api_agent'].execute(session["config"], result["params"])
            # Don't save current workflow when completing (it's done)
            system['memory'].clear_session(request.user_id, save_current=False)
            
            if not api_result["success"]:
                return ChatResponse(response=f"❌ Error: {api_result.get('error')}")
            
            response = system['supervisor'].format_response(api_result["api_response"], session["workflow_name"])
            return ChatResponse(response=response)
        
        # Start new workflow
        if decision["type"] == "start_workflow":
            workflow_name = decision["workflow_name"]
            config = system['workflows'][workflow_name]
            
            system['memory'].update_session(request.user_id, {
                "workflow_name": workflow_name,
                "config": config,
                "collected_params": {}
            })
            
            result = system['parameter_agent'].get_next_question(config, {}, "", None, None)
            
            if result["status"] == "need_input":
                system['memory'].update_session(request.user_id, {
                    "pending_param": result["param_name"],
                    "options": result.get("options")
                })
                intro = decision.get("response", "")
                return ChatResponse(response=f"{intro}\n\n{result['question']}", workflow=workflow_name)
            
            # No params needed - execute immediately
            api_result = system['api_agent'].execute(config, result["params"])
            system['memory'].clear_session(request.user_id)
            
            if not api_result["success"]:
                return ChatResponse(response=f"❌ Error: {api_result.get('error')}")
            
            response = system['supervisor'].format_response(api_result["api_response"], workflow_name)
            return ChatResponse(response=response, workflow=workflow_name)
        
        # Handle show collected
        if decision["type"] == "show_collected":
            summary = system['memory'].get_collected_summary(request.user_id)
            return ChatResponse(response=summary, workflow=session.get("workflow_name"))
        
        # Fallback
        return ChatResponse(response="I'm not sure how to help with that. Try saying 'help' to see what I can do.")
    
    except Exception as e:
        import traceback
        print(f"Error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/v1/agent/session/{user_id}")
async def clear_session(user_id: str):
    system = AgentSystem.get_instance()
    system['memory'].clear_session(user_id)
    return {"status": "cleared"}

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/api/v1/agent/health")
async def agent_health():
    system = AgentSystem.get_instance()
    report = system['health_check'].check_all_workflows(system['workflows'])
    return {"agent_status": "online", "workflows": report}

@app.get("/api/v1/agent/health/{workflow_name}")
async def workflow_health(workflow_name: str):
    system = AgentSystem.get_instance()
    for name, config in system['workflows'].items():
        if name.lower() == workflow_name.lower().replace("-", " ").replace("_", " "):
            return system['health_check'].check_workflow_health(config)
    raise HTTPException(status_code=404, detail=f"Workflow not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
