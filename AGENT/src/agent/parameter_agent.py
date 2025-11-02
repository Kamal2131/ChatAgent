from typing import Dict, Any, List, Optional

class ParameterAgent:
    """Collect parameters conversationally"""
    
    def __init__(self, llm_service, api_service):
        self.llm_service = llm_service
        self.api_service = api_service
    
    def get_next_question(self, config: Dict[str, Any], collected: Dict[str, Any],
                         user_input: str, pending_param: str = None, options: List = None) -> Dict[str, Any]:
        """Get next parameter question"""
        parameters = config.get("parameters", {})
        
        # Extract value from user input
        if user_input and pending_param and not self._is_initial(user_input):
            before_count = len(collected)
            self._extract_value(parameters, collected, user_input, pending_param, options)
            
            # Check if value was collected (validation passed)
            if pending_param in collected:
                print(f"   ✅ {pending_param}: {collected[pending_param]}")
            elif before_count == len(collected):
                # Validation failed, return same parameter
                print(f"   ❌ Validation failed for {pending_param}")
                return {
                    "status": "need_input",
                    "param_name": pending_param,
                    "options": options,
                    "question": "❌ Invalid input. Please try again.\n\n" + self._generate_question(pending_param, parameters[pending_param], options)
                }
        
        # Find next parameter
        for param_name, param_cfg in parameters.items():
            if param_name in collected:
                continue
            
            # Check dependencies
            depends_on = param_cfg.get("depends_on")
            if depends_on:
                deps = [depends_on] if isinstance(depends_on, str) else depends_on
                if not all(dep in collected for dep in deps):
                    continue
            
            # Skip optional with no API
            if not param_cfg.get("required") and param_cfg.get("default") is None and not param_cfg.get("api_call"):
                collected[param_name] = None
                continue
            
            # Fetch options if API call exists
            opts = []
            if param_cfg.get("api_call"):
                workflow_base_url = config.get("base_url")
                opts = self._fetch_options(param_cfg, collected, workflow_base_url)
                # If API failed and field is optional, use default
                if not opts and not param_cfg.get("required"):
                    collected[param_name] = param_cfg.get("default")
                    continue
                # If options fetched, treat as select type
                if opts:
                    param_cfg["type"] = "select"
                # If API failed but field is required, allow text input
                elif not opts and param_cfg.get("required"):
                    print(f"   ⚠️ API unavailable for {param_name}, allowing text input")
            
            return {
                "status": "need_input",
                "param_name": param_name,
                "options": opts,
                "question": self._generate_question(param_name, param_cfg, opts)
            }
        
        return {"status": "ready", "params": collected}
    
    def _is_initial(self, user_input: str) -> bool:
        return any(kw in user_input.lower() for kw in ["create", "make", "want", "need", "start"])
    
    def _extract_value(self, parameters: Dict, collected: Dict, user_input: str,
                      pending_param: str, options: List):
        param_cfg = parameters.get(pending_param)
        if not param_cfg:
            return
        
        # Handle skip keywords and empty input for optional fields
        if not param_cfg.get("required"):
            skip_keywords = ["skip", "pass", "next", "none"]
            user_lower = user_input.strip().lower()
            
            if user_lower in skip_keywords or not user_input.strip():
                default_val = param_cfg.get("default")
                collected[pending_param] = default_val
                print(f"   ⏭️ Skipped {pending_param} (default: {default_val})")
                return
        
        # Handle options (from API or static)
        if options:
            if user_input.isdigit():
                idx = int(user_input) - 1
                if 0 <= idx < len(options):
                    collected[pending_param] = options[idx]["value"]
                    return
                else:
                    # Invalid number - don't collect, will re-ask
                    print(f"   ⚠️ Invalid selection: {user_input} (valid: 1-{len(options)})")
                    return
            # Try to match by label
            for opt in options:
                if user_input.lower() in opt["label"].lower():
                    collected[pending_param] = opt["value"]
                    return
            # No match found - don't collect for required fields with options
            if param_cfg.get("required"):
                print(f"   ⚠️ Invalid option: {user_input}")
                return
            # Accept for optional fields
            collected[pending_param] = user_input.strip()
        else:
            # Validate text input for name fields
            field_type = param_cfg.get("type", "string")
            label_lower = param_cfg.get("label", "").lower()
            
            # Check if it's a name field and input is just a number
            if "name" in label_lower and user_input.strip().isdigit():
                print(f"   ⚠️ Invalid name: {user_input} (expected text, not number)")
                return
            
            collected[pending_param] = user_input.strip()
    
    def _generate_question(self, param_name: str, param_cfg: Dict, options: List) -> str:
        label = param_cfg.get("label", param_name)
        is_required = param_cfg.get("required")
        has_api = param_cfg.get("api_call")
        description = param_cfg.get("description", "")
        
        if options:
            # Dropdown with options
            status = "required" if is_required else "optional - type 'skip' to skip"
            q = f"📋 **{label}** ({status})\n"
            if description:
                q += f"\n📝 {description}\n"
            q += "\n"
            for i, opt in enumerate(options, 1):
                q += f"  {i}. {opt['label']}\n"
            q += f"\n➡️ Select 1-{len(options)} or type name"
            return q
        
        # Text input
        if has_api and not options:
            warning = "\n\n⚠️ API unavailable - please enter value manually"
        else:
            warning = ""
        
        if is_required:
            q = f"❓ **{label}** (required)"
        else:
            q = f"❓ **{label}** (optional - type 'skip' to skip)"
        
        if description:
            q += f"\n\n📝 {description}"
        
        return q + warning
    
    def _fetch_options(self, param_cfg: Dict, collected: Dict, workflow_base_url: str = None) -> List[Dict]:
        api_call = param_cfg.get("api_call", "")
        if not api_call:
            return []
        
        # Get base URL from parameter config or workflow config
        base_url = param_cfg.get("api_base_url") or workflow_base_url
        
        for key, value in collected.items():
            api_call = api_call.replace(f"{{{key}}}", str(value))
        
        endpoint = api_call.split("?")[0] if "?" in api_call else api_call
        params = None
        
        if "?" in api_call:
            params = {}
            for param in api_call.split("?")[1].split("&"):
                if "=" in param:
                    k, v = param.split("=", 1)
                    params[k] = v
        
        try:
            print(f"   🔍 Fetching: {base_url}{endpoint}")
            # Temporarily change base URL
            original_base = self.api_service.base_url
            if base_url:
                self.api_service.base_url = base_url
            
            response = self.api_service.get(endpoint, params=params)
            
            # Restore original base URL
            self.api_service.base_url = original_base
            
            response_field = param_cfg.get("response_field", "data")
            extracted = self._extract_field(response, response_field)
            
            if isinstance(extracted, list):
                opts = [{"label": str(item), "value": item} for item in extracted[:10]]
                print(f"   ✅ Found {len(opts)} options")
                return opts
        except Exception as e:
            print(f"   ❌ API Error: {e}")
            # Restore original base URL on error
            if base_url:
                self.api_service.base_url = original_base
        
        return []
    
    def _extract_field(self, data: Any, path: str) -> Any:
        """Extract field using JSON path notation"""
        if not path or path == "data":
            return data
        
        parts = path.replace("[].", ".").replace("[]", "").split(".")
        current = data
        
        for part in parts:
            if isinstance(current, dict):
                current = current.get(part, [])
            elif isinstance(current, list) and part in current[0] if current else False:
                current = [item.get(part) for item in current]
            else:
                return []
        
        return current
