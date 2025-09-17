"""
Core Tool interface for OpenClaudeCode
"""
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional, AsyncGenerator
import json


class ToolUseContext:
    """Context for tool execution"""
    def __init__(
        self,
        message_id: Optional[str] = None,
        agent_id: Optional[str] = None,
        safe_mode: bool = False,
        read_file_timestamps: Optional[Dict[str, int]] = None,
        options: Optional[Dict[str, Any]] = None
    ):
        self.message_id = message_id
        self.agent_id = agent_id
        self.safe_mode = safe_mode
        self.read_file_timestamps = read_file_timestamps or {}
        self.options = options or {}


class ValidationResult:
    """Result of input validation"""
    def __init__(self, result: bool, message: Optional[str] = None, error_code: Optional[int] = None, meta: Optional[Any] = None):
        self.result = result
        self.message = message
        self.error_code = error_code
        self.meta = meta


class Tool(ABC):
    """Base interface for all tools"""

    @property
    @abstractmethod
    def name(self) -> str:
        """Tool name"""
        pass

    @abstractmethod
    async def description(self) -> str:
        """Tool description"""
        pass

    @abstractmethod
    async def prompt(self, safe_mode: bool = False) -> str:
        """Tool prompt for AI"""
        pass

    @abstractmethod
    def is_read_only(self) -> bool:
        """Whether tool is read-only"""
        pass

    @abstractmethod
    def is_concurrency_safe(self) -> bool:
        """Whether tool can be used concurrently"""
        pass

    @abstractmethod
    async def is_enabled(self) -> bool:
        """Whether tool is enabled"""
        pass

    @abstractmethod
    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        """Whether tool needs permissions"""
        pass

    @abstractmethod
    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        """Validate tool input"""
        pass

    @abstractmethod
    def render_tool_use_message(self, input_data: Dict[str, Any], verbose: bool = False) -> str:
        """Render tool use message for display"""
        pass

    @abstractmethod
    def render_result_for_assistant(self, output: Any) -> str:
        """Render result for AI assistant"""
        pass

    @abstractmethod
    async def call(self, input_data: Dict[str, Any], context: ToolUseContext) -> AsyncGenerator[Dict[str, Any], None]:
        """Execute the tool"""
        pass


class SimpleTool(Tool):
    """Simplified tool implementation"""

    def __init__(self, name: str, description: str, prompt: str, is_read_only: bool = True):
        self._name = name
        self._description = description
        self._prompt = prompt
        self._is_read_only = is_read_only

    @property
    def name(self) -> str:
        return self._name

    async def description(self) -> str:
        return self._description

    async def prompt(self, safe_mode: bool = False) -> str:
        return self._prompt

    def is_read_only(self) -> bool:
        return self._is_read_only

    def is_concurrency_safe(self) -> bool:
        return True

    async def is_enabled(self) -> bool:
        return True

    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        return False

    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        return ValidationResult(True)

    def render_tool_use_message(self, input_data: Dict[str, Any], verbose: bool = False) -> str:
        return f"{self.name}: {json.dumps(input_data, indent=2) if verbose else json.dumps(input_data)}"

    def render_result_for_assistant(self, output: Any) -> str:
        return str(output)