"""
Agent Manager for handling sub-agents with AI integration using model_api
"""
from typing import Dict, Any, List, Optional, AsyncGenerator
from core.tool import ToolUseContext
from services.model_api import call_gpt
import asyncio
import json


class AgentManager:
    """Manager for sub-agents with AI integration"""

    def __init__(self):
        self.agents = {
            'general-purpose': {
                'description': 'General purpose agent for various tasks',
                'tools': ['View', 'Bash', 'Grep', 'Glob'],
                'model': 'task',  # Use task model pointer
                'temperature': 0.7
            },
            'code-reviewer': {
                'description': 'Agent specialized in code review and analysis',
                'tools': ['View', 'Grep'],
                'model': 'main',  # Use main model pointer
                'temperature': 0.3  # Lower temperature for precise analysis
            },
            'architect': {
                'description': 'Agent for system architecture design',
                'tools': ['View'],
                'model': 'reasoning',  # Use reasoning model pointer
                'temperature': 0.8  # Higher temperature for creative thinking
            },
            'test-writer': {
                'description': 'Agent for writing tests',
                'tools': ['View', 'Bash'],
                'model': 'task',  # Use task model pointer
                'temperature': 0.5
            }
        }

    async def get_available_agent_types(self) -> List[str]:
        """Get list of available agent types"""
        return list(self.agents.keys())

    async def get_agent_config(self, agent_type: str) -> Optional[Dict[str, Any]]:
        """Get configuration for a specific agent type"""
        return self.agents.get(agent_type)

    async def launch_agent(
        self,
        agent_type: str,
        description: str,
        prompt: str,
        model_name: Optional[str] = None,  # Ignored - model_api uses fixed model
        context: Optional[ToolUseContext] = None
    ) -> AsyncGenerator[Dict[str, Any], None]:
        """Launch a sub-agent to handle a task using model_api"""
        agent_config = await self.get_agent_config(agent_type)
        if not agent_config:
            raise ValueError(f"Agent type '{agent_type}' not found")

        # Prepare system message
        system_message = (f"You are a {agent_type} agent. {agent_config['description']}. "
                        f"You have access to the following tools: {', '.join(agent_config['tools'])}. "
                        f"Task description: {description}")

        # Prepare history with system message
        history = [
            {
                "role": "system",
                "content": system_message
            }
        ]

        # Execute AI completion using model_api
        try:
            # Since model_api is synchronous, run it in a thread
            def sync_call():
                return call_gpt(history, prompt)

            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(None, sync_call)

            # Yield the result as a single chunk
            yield {
                'type': 'result',
                'data': {
                    'response': result,
                    'agent_type': agent_type,
                    'tools_used': []  # Tool calling not supported with model_api
                }
            }

        except Exception as e:
            yield {
                'type': 'error',
                'data': {
                    'error': f"AI service error: {str(e)}",
                    'agent_type': agent_type
                }
            }


    async def register_agent(self, agent_type: str, config: Dict[str, Any]) -> None:
        """Register a new agent type"""
        if 'description' not in config or 'tools' not in config:
            raise ValueError("Agent config must include description and tools")

        self.agents[agent_type] = config

    async def unregister_agent(self, agent_type: str) -> None:
        """Unregister an agent type"""
        if agent_type in self.agents:
            del self.agents[agent_type]