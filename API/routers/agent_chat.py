from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, Optional
import sys
from pathlib import Path

# Add AGENT directory to path
agent_path = Path(__file__).parent.parent.parent / "AGENT"
sys.path.insert(0, str(agent_path))

from services.session_manager import session_manager
from services.llm_service import LLMServiceFactory
from services.api_service import HTTPAPIService
from agents.langgraph_supervisor import LangGraphSupervisorAgent
from agents.parameter_collector_ui import ParameterCollectorUI
from agents.api_executor_agent import APIExecutorAgent
from agents.chat_helper_agent import ChatHelperAgent
from utils.config_loader import ConfigLoader
import os

router = APIRouter(prefix="/agent", tags=["agent"])

# Initialize agent system
CONFIG_DIR = agent_path / "config" / "workflows"
BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
LLM_TYPE = os.getenv("LLM_TYPE", "openai")

llm_service = LLMServiceFactory.create(LLM_TYPE)
api_service = HTTPAPIService(base_url=BASE_URL)
workflows = ConfigLoader.load_all_configs(str(CONFIG_DIR))

supervisor = LangGraphSupervisorAgent(llm_service, workflows)
parameter_collector = ParameterCollectorUI(llm_service, api_service)
api_executor = APIExecutorAgent(api_service)
chat_helper = ChatHelperAgent(llm_service, workflows)

class ChatRequest(BaseModel):
    user_id: str
    message: str

class ChatResponse(BaseModel):
    response: str
    workflow_name: Optional[str] = None
    pending_param: Optional[str] = None
    options: Optional[list] = None
    conversation_history: list

@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    """Stateless chat endpoint - tracks state by user_id"""
    
    # Get session for user_id
    session = session_manager.get_session(request.user_id)
    session.conversation_memory.add_message("user", request.message)
    
    # Check general chat
    if not session.workflow_name and chat_helper.is_general_chat(request.message):
        response = chat_helper.generate_helpful_response(request.message)
        session.conversation_memory.add_message("assistant", response)
        
        return ChatResponse(
            response=response,
            conversation_history=session.conversation_memory.get_history()
        )
    
    # If collecting parameters
    if session.workflow_name and session.pending_param:
        param_name = session.pending_param
        options = session.options
        
        value = parameter_collector.process_user_response(param_name, request.message, options)
        
        if value:
            session.collected_params[param_name] = value
            response = f"✅ Selected {param_name}: {value}\n\n"
        else:
            return ChatResponse(
                response="❌ I didn't understand. Please try again.",
                workflow_name=session.workflow_name,
                pending_param=session.pending_param,
                options=[opt["label"] for opt in (session.options or [])],
                conversation_history=session.conversation_memory.get_history()
            )
        
        result = parameter_collector.collect_parameters_step(
            session.config, request.message, session.collected_params
        )
        
        if result["status"] == "need_input":
            session.pending_param = result["param_name"]
            session.options = result.get("options")
            session.collected_params = result["collected_params"]
            
            response += result["prompt"]
            session.conversation_memory.add_message("assistant", response)
            
            return ChatResponse(
                response=response,
                workflow_name=session.workflow_name,
                pending_param=session.pending_param,
                options=[opt["label"] for opt in (result.get("options") or [])],
                conversation_history=session.conversation_memory.get_history()
            )
        
        elif result["status"] == "complete":
            response += "\n🚀 Executing API call...\n\n"
            
            api_result = api_executor.execute(session.config, result["collected_params"])
            
            if api_result.get("success", True):
                response += supervisor.generate_response(api_result, session.workflow_name)
            else:
                response += f"❌ Error: {api_result.get('error', 'Unknown error')}"
            
            session.reset_workflow()
            session.conversation_memory.add_message("assistant", response)
            
            return ChatResponse(
                response=response,
                conversation_history=session.conversation_memory.get_history()
            )
    
    # New workflow
    workflow_name = supervisor.route_request(request.message)
    
    if not workflow_name:
        response = chat_helper.generate_helpful_response(request.message)
        session.conversation_memory.add_message("assistant", response)
        
        return ChatResponse(
            response=response,
            conversation_history=session.conversation_memory.get_history()
        )
    
    config = workflows[workflow_name]
    session.workflow_name = workflow_name
    session.config = config
    session.collected_params = {}
    
    response = f"📋 **Workflow:** {workflow_name}\n\n"
    result = parameter_collector.collect_parameters_step(config, request.message, {})
    
    if result["status"] == "need_input":
        session.pending_param = result["param_name"]
        session.options = result.get("options")
        session.collected_params = result["collected_params"]
        
        response += result["prompt"]
        session.conversation_memory.add_message("assistant", response)
        
        return ChatResponse(
            response=response,
            workflow_name=session.workflow_name,
            pending_param=session.pending_param,
            options=[opt["label"] for opt in (result.get("options") or [])],
            conversation_history=session.conversation_memory.get_history()
        )
    
    elif result["status"] == "complete":
        response += "\n🚀 Executing API call...\n\n"
        
        api_result = api_executor.execute(config, result["collected_params"])
        
        if api_result.get("success", True):
            response += supervisor.generate_response(api_result, workflow_name)
        else:
            response += f"❌ Error: {api_result.get('error', 'Unknown error')}"
        
        session.reset_workflow()
        session.conversation_memory.add_message("assistant", response)
        
        return ChatResponse(
            response=response,
            conversation_history=session.conversation_memory.get_history()
        )

@router.get("/session/{user_id}")
def get_session(user_id: str):
    """Get session state for user_id"""
    session = session_manager.get_session(user_id)
    return session.to_dict()

@router.delete("/session/{user_id}")
def clear_session(user_id: str):
    """Clear session for user_id"""
    session_manager.clear_session(user_id)
    return {"message": "Session cleared"}
