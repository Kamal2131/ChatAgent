from typing import Dict, Any

class APIAgent:
    """Execute API calls with collected parameters"""
    
    def __init__(self, api_service):
        self.api_service = api_service
    
    def execute(self, config: Dict[str, Any], parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute API call"""
        method = config.get("method", "GET").upper()
        endpoint = config.get("endpoint", "")
        base_url = config.get("base_url")
        
        # Replace path parameters
        for key, value in parameters.items():
            endpoint = endpoint.replace(f"{{{key}}}", str(value))
        
        # Separate query and body params
        query_params = {}
        body_params = {}
        
        param_configs = config.get("parameters", {})
        for param_name, param_value in parameters.items():
            # Skip None/null values for optional fields
            if param_value is None:
                continue
            
            param_config = param_configs.get(param_name, {})
            location = param_config.get("location", "body")
            
            if location == "query":
                query_params[param_name] = param_value
            elif location != "path":
                body_params[param_name] = param_value
        
        try:
            print(f"\n🔧 {method} {base_url or ''}{endpoint}")
            print(f"📦 Body: {body_params}")
            
            # Temporarily change base URL if specified
            original_base = self.api_service.base_url
            if base_url:
                self.api_service.base_url = base_url
            
            if method == "GET":
                result = self.api_service.get(endpoint, params=query_params or None)
            elif method == "POST":
                result = self.api_service.post(endpoint, json=body_params)
            elif method == "PUT":
                result = self.api_service.put(endpoint, json=body_params)
            elif method == "PATCH":
                result = self.api_service.patch(endpoint, json=body_params)
            elif method == "DELETE":
                result = self.api_service.delete(endpoint)
            else:
                raise ValueError(f"Unsupported method: {method}")
            
            # Restore original base URL
            self.api_service.base_url = original_base
            
            print("✅ Success")
            return {"success": True, "api_response": result}
        
        except Exception as e:
            print(f"❌ Failed: {e}")
            # Restore original base URL on error
            if base_url:
                self.api_service.base_url = original_base
            return {"success": False, "error": str(e)}
