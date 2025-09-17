"""
Tool registry for managing all available tools
"""
from typing import Dict, List, Optional
from .tool import Tool
import asyncio


class ToolRegistry:
    """Registry for managing tools"""

    def __init__(self):
        self._tools: Dict[str, Tool] = {}
        self._enabled_tools: Dict[str, bool] = {}

    def register_tool(self, tool: Tool) -> None:
        """Register a tool"""
        self._tools[tool.name] = tool
        self._enabled_tools[tool.name] = True

    def unregister_tool(self, tool_name: str) -> None:
        """Unregister a tool"""
        if tool_name in self._tools:
            del self._tools[tool_name]
            del self._enabled_tools[tool_name]

    def get_tool(self, tool_name: str) -> Optional[Tool]:
        """Get a tool by name"""
        return self._tools.get(tool_name)

    async def get_all_tools(self) -> List[Tool]:
        """Get all enabled tools"""
        tools = []
        for tool_name, tool in self._tools.items():
            if self._enabled_tools.get(tool_name, False) and await tool.is_enabled():
                tools.append(tool)
        return tools

    async def get_read_only_tools(self) -> List[Tool]:
        """Get all enabled read-only tools"""
        tools = []
        for tool_name, tool in self._tools.items():
            if (self._enabled_tools.get(tool_name, False) and
                await tool.is_enabled() and
                tool.is_read_only()):
                tools.append(tool)
        return tools

    def enable_tool(self, tool_name: str) -> None:
        """Enable a tool"""
        if tool_name in self._tools:
            self._enabled_tools[tool_name] = True

    def disable_tool(self, tool_name: str) -> None:
        """Disable a tool"""
        if tool_name in self._tools:
            self._enabled_tools[tool_name] = False

    def list_tools(self) -> List[str]:
        """List all registered tool names"""
        return list(self._tools.keys())


# Global tool registry instance
tool_registry = ToolRegistry()