import requests
from typing import Dict, Any, Optional

class APIToolService:
    """Execute HTTP API calls"""
    
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
    
    def call(self, method: str, endpoint: str, **kwargs) -> Dict[str, Any]:
        """Execute HTTP request"""
        url = f"{self.base_url}{endpoint}" if not endpoint.startswith('http') else endpoint
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise Exception(f"{method} {url} failed: {str(e)}")
    
    def get(self, endpoint: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        return self.call("GET", endpoint, params=params)
    
    def post(self, endpoint: str, json: Optional[Dict] = None) -> Dict[str, Any]:
        return self.call("POST", endpoint, json=json)
    
    def put(self, endpoint: str, json: Optional[Dict] = None) -> Dict[str, Any]:
        return self.call("PUT", endpoint, json=json)
    
    def patch(self, endpoint: str, json: Optional[Dict] = None) -> Dict[str, Any]:
        return self.call("PATCH", endpoint, json=json)
    
    def delete(self, endpoint: str) -> Dict[str, Any]:
        return self.call("DELETE", endpoint)
