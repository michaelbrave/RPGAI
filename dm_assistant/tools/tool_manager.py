"""Tool system manager for DM Assistant plugins."""

import importlib
import importlib.util
import inspect
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional


class DMTool(ABC):
    """Base class for all DM tools."""

    def __init__(self):
        """Initialize the tool."""
        self.name = ""
        self.description = ""
        self.capabilities = []
        
    @abstractmethod
    def execute(self, command: str, **kwargs) -> Any:
        """Execute a tool command.
        
        Args:
            command: Command to execute
            **kwargs: Additional arguments
            
        Returns:
            Command result
        """
        pass
        
    def get_help(self) -> str:
        """Return help text for this tool.
        
        Returns:
            Help text describing the tool and its capabilities
        """
        help_text = f"Tool: {self.name}\n"
        help_text += f"Description: {self.description}\n"
        if self.capabilities:
            help_text += f"Capabilities: {', '.join(self.capabilities)}\n"
        return help_text
        
    def validate_command(self, command: str) -> bool:
        """Validate if a command is supported by this tool.
        
        Args:
            command: Command to validate
            
        Returns:
            True if command is supported
        """
        return command in self.capabilities


class ToolManager:
    """Manages and coordinates all DM tools."""

    def __init__(self, tools_directory: Optional[str] = None):
        """Initialize the tool manager.
        
        Args:
            tools_directory: Optional path to tools directory
        """
        self.tools: Dict[str, DMTool] = {}
        self.tools_directory = Path(tools_directory) if tools_directory else Path(__file__).parent
        self.load_plugins()
        
    def load_plugins(self) -> None:
        """Load all available tool plugins."""
        # Look for plugin directories
        for plugin_dir in self.tools_directory.iterdir():
            if plugin_dir.is_dir() and not plugin_dir.name.startswith('_'):
                self._load_plugin_from_directory(plugin_dir)
                
    def _load_plugin_from_directory(self, plugin_dir: Path) -> None:
        """Load a plugin from a directory.
        
        Args:
            plugin_dir: Path to plugin directory
        """
        plugin_file = plugin_dir / 'plugin.py'
        if not plugin_file.exists():
            return
            
        try:
            # Import the plugin module
            spec = importlib.util.spec_from_file_location(
                f"{plugin_dir.name}_plugin", 
                plugin_file
            )
            if spec is None or spec.loader is None:
                return
                
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            
            # Find DMTool subclasses in the module
            for name, obj in inspect.getmembers(module, inspect.isclass):
                if (issubclass(obj, DMTool) and 
                    obj is not DMTool and 
                    not inspect.isabstract(obj)):
                    
                    # Instantiate the tool
                    tool_instance = obj()
                    self.register_tool(tool_instance)
                    break
                    
        except Exception as e:
            print(f"Error loading plugin from {plugin_dir}: {e}")
            
    def register_tool(self, tool: DMTool) -> None:
        """Register a new tool.
        
        Args:
            tool: Tool instance to register
        """
        if not tool.name:
            print(f"Warning: Tool {type(tool).__name__} has no name set")
            return
            
        if tool.name in self.tools:
            print(f"Warning: Tool {tool.name} already registered, replacing")
            
        self.tools[tool.name] = tool
        
    def unregister_tool(self, tool_name: str) -> bool:
        """Unregister a tool.
        
        Args:
            tool_name: Name of tool to unregister
            
        Returns:
            True if tool was unregistered
        """
        if tool_name in self.tools:
            del self.tools[tool_name]
            return True
        return False
        
    def execute_tool(self, tool_name: str, command: str, **kwargs) -> Any:
        """Execute a tool command.
        
        Args:
            tool_name: Name of the tool
            command: Command to execute
            **kwargs: Additional arguments for the command
            
        Returns:
            Command result
            
        Raises:
            ValueError: If tool not found or command not supported
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool not found: {tool_name}")
            
        tool = self.tools[tool_name]
        
        if not tool.validate_command(command):
            raise ValueError(f"Command '{command}' not supported by tool '{tool_name}'")
            
        try:
            return tool.execute(command, **kwargs)
        except Exception as e:
            raise RuntimeError(f"Error executing {tool_name}.{command}: {e}")
            
    def get_tool(self, tool_name: str) -> Optional[DMTool]:
        """Get a tool instance by name.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Tool instance or None if not found
        """
        return self.tools.get(tool_name)
        
    def list_tools(self) -> Dict[str, Dict[str, Any]]:
        """List all available tools and their capabilities.
        
        Returns:
            Dictionary of tool information
        """
        tools_info = {}
        for name, tool in self.tools.items():
            tools_info[name] = {
                'description': tool.description,
                'capabilities': tool.capabilities.copy()
            }
        return tools_info
        
    def get_tool_names(self) -> List[str]:
        """Get list of all registered tool names.
        
        Returns:
            List of tool names
        """
        return list(self.tools.keys())
        
    def find_tools_with_capability(self, capability: str) -> List[str]:
        """Find tools that have a specific capability.
        
        Args:
            capability: Capability to search for
            
        Returns:
            List of tool names that have the capability
        """
        matching_tools = []
        for name, tool in self.tools.items():
            if capability in tool.capabilities:
                matching_tools.append(name)
        return matching_tools
        
    def get_help_for_tool(self, tool_name: str) -> str:
        """Get help text for a specific tool.
        
        Args:
            tool_name: Name of the tool
            
        Returns:
            Help text for the tool
        """
        if tool_name not in self.tools:
            return f"Tool '{tool_name}' not found"
            
        return self.tools[tool_name].get_help()
        
    def get_all_help(self) -> str:
        """Get help text for all registered tools.
        
        Returns:
            Combined help text for all tools
        """
        if not self.tools:
            return "No tools registered"
            
        help_sections = []
        for name, tool in self.tools.items():
            help_sections.append(tool.get_help())
            
        return "\n" + "="*50 + "\n".join(help_sections)
        
    def reload_plugins(self) -> None:
        """Reload all plugins from disk."""
        self.tools.clear()
        self.load_plugins()