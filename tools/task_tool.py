"""
Task Tool implementation for sub-agents
"""
from typing import Dict, Any, AsyncGenerator, Optional
from core.tool import Tool, ToolUseContext, ValidationResult, SimpleTool
from agents.manager import AgentManager


class TaskTool(SimpleTool):
    """Tool for launching sub-agents"""

    def __init__(self):
        super().__init__(
            name="Task",
            description="Launch a new agent to handle complex tasks",
            prompt="Use this tool to delegate tasks to specialized sub-agents.",
            is_read_only=False
        )
        self.agent_manager = AgentManager()

    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        return False  # Task tool itself doesn't need permissions

    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        description = input_data.get('description')
        prompt = input_data.get('prompt')
        subagent_type = input_data.get('subagent_type')

        if not description:
            return ValidationResult(False, "description is required")

        if not prompt:
            return ValidationResult(False, "prompt is required")

        # Validate subagent type if specified
        if subagent_type:
            available_agents = await self.agent_manager.get_available_agent_types()
            if subagent_type not in available_agents:
                return ValidationResult(
                    False,
                    f"Agent type '{subagent_type}' not found. Available: {', '.join(available_agents)}"
                )

        return ValidationResult(True)

    async def call(self, input_data: Dict[str, Any], context: ToolUseContext) -> AsyncGenerator[Dict[str, Any], None]:
        description = input_data['description']
        prompt = input_data['prompt']
        subagent_type = input_data.get('subagent_type', 'general-purpose')
        model_name = input_data.get('model_name')

        try:
            # Launch the sub-agent and stream results
            async for chunk in self.agent_manager.launch_agent(
                agent_type=subagent_type,
                description=description,
                prompt=prompt,
                model_name=model_name,
                context=context
            ):
                yield chunk

        except Exception as e:
            yield {
                'type': 'error',
                'data': {
                    'error': str(e),
                    'description': description,
                    'subagent_type': subagent_type
                }
            }

    def render_result_for_assistant(self, output: Any) -> str:
        if isinstance(output, dict):
            result = f"Sub-agent execution completed."
            if 'response' in output:
                result += f"\nResponse:\n{output['response']}"
            if 'tools_used' in output:
                result += f"\nTools used: {output['tools_used']}"
            return result
        return str(output)