from typing import Dict, List, Any
import time

class HealthCheckService:
    """Check health of API endpoints for each workflow"""
    
    def __init__(self, api_service):
        self.api_service = api_service
        self.cache = {}
        self.cache_ttl = 60  # Cache for 60 seconds
    
    def check_workflow_health(self, workflow_config: Dict[str, Any]) -> Dict[str, Any]:
        """Check health of all endpoints in a workflow"""
        workflow_name = workflow_config.get("api_name", "Unknown")
        main_endpoint = workflow_config.get("endpoint", "")
        method = workflow_config.get("method", "GET")
        
        result = {
            "workflow": workflow_name,
            "main_endpoint": main_endpoint,
            "main_endpoint_status": "unknown",
            "dependent_endpoints": [],
            "overall_status": "healthy"
        }
        
        # Check main endpoint (only for GET)
        if method == "GET":
            result["main_endpoint_status"] = self._check_endpoint(main_endpoint)
            if result["main_endpoint_status"] != "healthy":
                result["overall_status"] = "degraded"
        
        # Check dependent API calls
        parameters = workflow_config.get("parameters", {})
        for param_name, param_config in parameters.items():
            api_call = param_config.get("api_call")
            if api_call:
                # Extract base endpoint (remove query params)
                base_endpoint = api_call.split("?")[0]
                status = self._check_endpoint(base_endpoint)
                
                result["dependent_endpoints"].append({
                    "parameter": param_name,
                    "endpoint": base_endpoint,
                    "status": status
                })
                
                if status != "healthy":
                    result["overall_status"] = "degraded"
        
        return result
    
    def check_all_workflows(self, workflows: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
        """Check health of all workflows"""
        results = []
        healthy_count = 0
        degraded_count = 0
        
        for workflow_name, workflow_config in workflows.items():
            health = self.check_workflow_health(workflow_config)
            results.append(health)
            
            if health["overall_status"] == "healthy":
                healthy_count += 1
            else:
                degraded_count += 1
        
        return {
            "total_workflows": len(workflows),
            "healthy": healthy_count,
            "degraded": degraded_count,
            "workflows": results
        }
    
    def _check_endpoint(self, endpoint: str) -> str:
        """Check if endpoint is accessible"""
        # Check cache
        cache_key = endpoint
        if cache_key in self.cache:
            cached_time, cached_status = self.cache[cache_key]
            if time.time() - cached_time < self.cache_ttl:
                return cached_status
        
        try:
            # Try to call endpoint
            self.api_service.get(endpoint)
            status = "healthy"
        except Exception as e:
            error_msg = str(e).lower()
            if "connection" in error_msg or "refused" in error_msg:
                status = "unavailable"
            elif "404" in error_msg:
                status = "not_found"
            elif "timeout" in error_msg:
                status = "timeout"
            else:
                status = "error"
        
        # Cache result
        self.cache[cache_key] = (time.time(), status)
        return status
    
    def get_workflow_status_summary(self, workflow_config: Dict[str, Any]) -> str:
        """Get human-readable status summary"""
        health = self.check_workflow_health(workflow_config)
        workflow_name = health["workflow"]
        
        if health["overall_status"] == "healthy":
            return f"✅ {workflow_name}: All endpoints healthy"
        
        issues = []
        if health["main_endpoint_status"] not in ["healthy", "unknown"]:
            issues.append(f"Main endpoint: {health['main_endpoint_status']}")
        
        for dep in health["dependent_endpoints"]:
            if dep["status"] != "healthy":
                issues.append(f"{dep['parameter']}: {dep['status']}")
        
        return f"⚠️ {workflow_name}: {', '.join(issues)}"
