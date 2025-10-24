"""
Utility functions for tool management and decorators.
"""
import functools
from typing import Any, Dict, List, Optional, Callable, Union
from pydantic import BaseModel, create_model
import inspect
import json
from logging_config import get_logger

# Configure logging with Loguru
logger = get_logger(__name__)


class ToolInfo:
    """Container for tool metadata"""
    def __init__(self, name: str, description: str, parameters: Dict[str, Any], func: Callable):
        self.name = name
        self.description = description
        self.parameters = parameters
        self.func = func
        self.inputSchema = parameters


def tool(
    name: Optional[str] = None,
    description: Optional[str] = None,
    parameters: Optional[Dict[str, Any]] = None
):
    """
    Decorator for marking functions as tools, similar to mcp.tool() or langgraph tool()
    
    Args:
        name: Tool name (defaults to function name)
        description: Tool description (defaults to function docstring)
        parameters: JSON schema for parameters (auto-generated from function signature if not provided)
    
    Returns:
        Decorated function with tool metadata
    """
    def decorator(func: Callable) -> Callable:
        # Get function metadata
        func_name = name or func.__name__
        func_description = description or func.__doc__ or "No description available"
        
        # Auto-generate parameters schema if not provided
        if parameters is None:
            func_parameters = _generate_schema_from_function(func)
        else:
            func_parameters = parameters
        
        # Create tool info object
        tool_info = ToolInfo(
            name=func_name,
            description=func_description,
            parameters=func_parameters,
            func=func
        )
        
        # Attach tool metadata to function
        func._tool_info = tool_info
        func._is_tool = True
        
        # Preserve original function behavior
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        
        # Copy tool metadata to wrapper
        wrapper._tool_info = tool_info
        wrapper._is_tool = True
        
        return wrapper
    
    return decorator


def _generate_schema_from_function(func: Callable) -> Dict[str, Any]:
    """
    Generate JSON schema from function signature using Pydantic
    """
    try:
        # Get function signature
        sig = inspect.signature(func)
        
        # Create a Pydantic model from the function parameters
        fields = {}
        for param_name, param in sig.parameters.items():
            if param_name == 'self':
                continue
                
            # Get parameter type annotation
            param_type = param.annotation
            if param_type == inspect.Parameter.empty:
                param_type = str  # Default to string
            
            # Handle Union types - try to find a Pydantic model first
            if hasattr(param_type, '__origin__') and param_type.__origin__ is Union:
                args = param_type.__args__
                # Look for a Pydantic model in the Union
                pydantic_model = None
                for arg in args:
                    if arg is not type(None) and hasattr(arg, 'model_json_schema'):
                        pydantic_model = arg
                        break
                
                if pydantic_model:
                    # Use the Pydantic model's schema
                    param_type = pydantic_model
                else:
                    # If it's Optional (Union with None), extract the non-None type
                    if len(args) == 2 and type(None) in args:
                        param_type = args[0] if args[1] is type(None) else args[1]
                    # For other Union types, try to use the first non-None type
                    elif len(args) > 1:
                        # Find the first non-None type that's not a generic
                        for arg in args:
                            if arg is not type(None) and not hasattr(arg, '__origin__'):
                                param_type = arg
                                break
                        else:
                            # If all are generics, use the first one
                            param_type = args[0] if args else str
            
            # Handle complex types like Dict, List, etc.
            if hasattr(param_type, '__origin__'):
                if param_type.__origin__ is dict:
                    param_type = dict
                elif param_type.__origin__ is list:
                    param_type = list
                elif param_type.__origin__ is tuple:
                    param_type = tuple
            
            # Set default value if available
            default_value = param.default if param.default != inspect.Parameter.empty else ...
            
            fields[param_name] = (param_type, default_value)
        
        # Create Pydantic model
        if fields:
            model = create_model(f"{func.__name__}Params", **fields)
            return model.model_json_schema()
        else:
            return {
                "type": "object",
                "properties": {},
                "required": []
            }
    
    except Exception as e:
        # Fallback to basic schema with better error handling
        logger.warning(f"Could not generate schema for {func.__name__}: {e}")
        return {
            "type": "object",
            "properties": {},
            "required": []
        }


def get_tool_info(func: Callable) -> Optional[ToolInfo]:
    """
    Get tool information from a decorated function
    
    Args:
        func: Function decorated with @tool
        
    Returns:
        ToolInfo object or None if not a tool
    """
    return getattr(func, '_tool_info', None)


def is_tool(func: Callable) -> bool:
    """
    Check if a function is decorated as a tool
    
    Args:
        func: Function to check
        
    Returns:
        True if function is a tool, False otherwise
    """
    return getattr(func, '_is_tool', False)


def extract_tools_from_module(module) -> List[ToolInfo]:
    """
    Extract all tool-decorated functions from a module
    
    Args:
        module: Python module to scan
        
    Returns:
        List of ToolInfo objects
    """
    tools = []
    
    for name in dir(module):
        obj = getattr(module, name)
        if callable(obj) and is_tool(obj):
            tool_info = get_tool_info(obj)
            if tool_info:
                tools.append(tool_info)
    
    return tools


def format_tool_for_llm(tool_info: ToolInfo) -> str:
    """
    Format a single tool for LLM consumption
    
    Args:
        tool_info: ToolInfo object
        
    Returns:
        Formatted tool description string
    """
    # Extract parameter details
    params = tool_info.parameters
    param_details = []
    
    if 'properties' in params:
        for param_name, param_info in params['properties'].items():
            param_type = param_info.get('type', 'unknown')
            param_desc = param_info.get('description', '')
            
            if param_desc:
                param_details.append(f"{param_name} ({param_type}): {param_desc}")
            else:
                param_details.append(f"{param_name} ({param_type})")
    
    params_str = ', '.join(param_details) if param_details else 'no parameters'
    
    return f"{tool_info.name}({params_str}) - {tool_info.description}"


def format_tools_for_llm(tools: List[ToolInfo]) -> List[str]:
    """
    Format multiple tools for LLM consumption
    
    Args:
        tools: List of ToolInfo objects
        
    Returns:
        List of formatted tool description strings
    """
    return [format_tool_for_llm(tool) for tool in tools]


def generate_tools_for_llm(tools: List[ToolInfo]) -> List[dict]:
    """
    Generate tool definitions in the format expected by LLMs for tool calling
    
    Args:
        tools: List of ToolInfo objects or tool functions
        
    Returns:
        List of tool definitions with proper JSON schema for LLM consumption
    """
    llm_tools = []
    
    for tool in tools:
        try:
            # Handle both ToolInfo objects and tool functions
            if hasattr(tool, '_tool_info'):
                tool_info = tool._tool_info
            elif hasattr(tool, 'name'):  # Already a ToolInfo object
                tool_info = tool
            else:
                # Try to extract tool info from function
                tool_info = get_tool_info(tool)
                if not tool_info:
                    continue
            
            # Create tool definition in the format expected by LLMs
            tool_def = {
                "type": "function",
                "function": {
                    "name": tool_info.name,
                    "description": tool_info.description,
                    "parameters": tool_info.inputSchema
                }
            }
            
            llm_tools.append(tool_def)
            logger.info(f"Added LLM tool definition: {tool_info.name}")
            
        except Exception as e:
            logger.error(f"Error processing tool for LLM: {e}")
    
    return llm_tools


class ToolRegistry:
    """
    Registry for managing and calling tools, similar to LangGraph's tool nodes.
    Handles both standalone functions and class methods.
    """
    
    def __init__(self):
        self.tools: Dict[str, Callable] = {}
        self.tool_objects: Dict[str, Any] = {}  # Store object instances for class methods
        self.tool_info: Dict[str, ToolInfo] = {}
    
    def register_function(self, func: Callable, name: Optional[str] = None) -> str:
        """
        Register a standalone function as a tool
        
        Args:
            func: Function to register
            name: Optional custom name (defaults to function name)
            
        Returns:
            Registered tool name
        """
        tool_name = name or func.__name__
        
        if not is_tool(func):
            raise ValueError(f"Function {func.__name__} is not decorated with @tool")
        
        tool_info = get_tool_info(func)
        if not tool_info:
            raise ValueError(f"Could not extract tool info from {func.__name__}")
        
        self.tools[tool_name] = func
        self.tool_info[tool_name] = tool_info
        logger.info(f"Registered function tool: {tool_name}")
        
        return tool_name
    
    def register_class_method(self, obj: Any, method_name: str, tool_name: Optional[str] = None) -> str:
        """
        Register a class method as a tool
        
        Args:
            obj: Object instance containing the method
            method_name: Name of the method to register
            tool_name: Optional custom name (defaults to method name)
            
        Returns:
            Registered tool name
        """
        if not hasattr(obj, method_name):
            raise ValueError(f"Object {type(obj).__name__} has no method {method_name}")
        
        method = getattr(obj, method_name)
        if not is_tool(method):
            raise ValueError(f"Method {method_name} is not decorated with @tool")
        
        tool_name = tool_name or f"{type(obj).__name__}.{method_name}"
        
        self.tools[tool_name] = method
        self.tool_objects[tool_name] = obj
        self.tool_info[tool_name] = get_tool_info(method)
        logger.info(f"Registered class method tool: {tool_name}")
        
        return tool_name
    
    def register_from_module(self, module, prefix: str = "") -> List[str]:
        """
        Register all tool-decorated functions from a module
        
        Args:
            module: Python module to scan
            prefix: Optional prefix for tool names
            
        Returns:
            List of registered tool names
        """
        registered_tools = []
        tools = extract_tools_from_module(module)
        
        for tool_info in tools:
            tool_name = f"{prefix}{tool_info.name}" if prefix else tool_info.name
            self.tools[tool_name] = tool_info.func
            self.tool_info[tool_name] = tool_info
            registered_tools.append(tool_name)
            logger.info(f"Registered module tool: {tool_name}")
        
        return registered_tools
    
    async def call_tool(self, tool_name: str, **kwargs) -> Any:
        """
        Call a registered tool with the given arguments
        
        Args:
            tool_name: Name of the tool to call
            **kwargs: Arguments to pass to the tool
            
        Returns:
            Tool execution result
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found in registry")
        
        tool_func = self.tools[tool_name]
        
        # For class methods, we need to bind the method to the object
        if tool_name in self.tool_objects:
            obj = self.tool_objects[tool_name]
            bound_method = tool_func.__get__(obj, type(obj))
            result = bound_method(**kwargs)
        else:
            result = tool_func(**kwargs)
        
        # Check if the result is a coroutine and await it
        if hasattr(result, '__await__'):
            return await result
        else:
            return result
    
    def get_available_tools(self) -> List[str]:
        """Get list of all registered tool names"""
        return list(self.tools.keys())
    
    def get_tool_info(self, tool_name: str) -> Optional[ToolInfo]:
        """Get tool information for a specific tool"""
        return self.tool_info.get(tool_name)
    
    def get_llm_tools(self) -> List[dict]:
        """Get all tools in LLM format"""
        return generate_tools_for_llm(list(self.tool_info.values()))
    
    def list_tools(self) -> Dict[str, str]:
        """Get a simple list of tools with their descriptions"""
        return {
            name: info.description 
            for name, info in self.tool_info.items()
        }
