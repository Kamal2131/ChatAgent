from typing import Dict, Any, TypedDict, List
from langgraph.graph import StateGraph, END

class WorkflowState(TypedDict):
    config: Dict[str, Any]
    user_input: str
    collected_params: Dict[str, Any]
    current_param: str
    options: List[Dict]
    api_response: Dict[str, Any]
    error: str

class DynamicWorkflowBuilder:
    """Build LangGraph workflows dynamically from JSON"""
    
    def __init__(self, param_collector, api_executor):
        self.param_collector = param_collector
        self.api_executor = api_executor
    
    def build_graph(self, config: Dict[str, Any]) -> StateGraph:
        """Build workflow graph from configuration"""
        workflow = StateGraph(WorkflowState)
        
        workflow.add_node("collect_param", self._collect_param_node)
        workflow.add_node("execute_api", self._execute_api_node)
        workflow.add_node("handle_error", self._handle_error_node)
        
        workflow.set_entry_point("collect_param")
        
        workflow.add_conditional_edges(
            "collect_param",
            self._check_collection_status,
            {"continue": "collect_param", "ready": "execute_api", "error": "handle_error"}
        )
        
        workflow.add_edge("execute_api", END)
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def _collect_param_node(self, state: WorkflowState) -> WorkflowState:
        result = self.param_collector.get_next_question(
            state["config"],
            state.get("collected_params", {}),
            state.get("user_input", ""),
            state.get("current_param"),
            state.get("options")
        )
        
        if result["status"] == "ready":
            state["collected_params"] = result["params"]
        else:
            state["current_param"] = result["param_name"]
            state["options"] = result.get("options", [])
        
        return state
    
    def _execute_api_node(self, state: WorkflowState) -> WorkflowState:
        result = self.api_executor.execute(state["config"], state["collected_params"])
        state["api_response"] = result
        if not result.get("success"):
            state["error"] = result.get("error", "API failed")
        return state
    
    def _handle_error_node(self, state: WorkflowState) -> WorkflowState:
        print(f"Error: {state.get('error')}")
        return state
    
    def _check_collection_status(self, state: WorkflowState) -> str:
        if state.get("error"):
            return "error"
        if state.get("collected_params") and not state.get("current_param"):
            return "ready"
        return "continue"
