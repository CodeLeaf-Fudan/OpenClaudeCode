"""
Main CLI interface for OpenClaudeCode
"""
import argparse
import asyncio
import json
import sys
from typing import Dict, Any, Optional

from core.registry import tool_registry
from tools.file_read_tool import FileReadTool
from tools.bash_tool import BashTool
from tools.grep_tool import GrepTool
from tools.task_tool import TaskTool


class OpenClaudeCode:
    """Main OpenClaudeCode application"""

    def __init__(self):
        self.setup_tools()

    def setup_tools(self):
        """Register all available tools"""
        tool_registry.register_tool(FileReadTool())
        tool_registry.register_tool(BashTool())
        tool_registry.register_tool(GrepTool())
        tool_registry.register_tool(TaskTool())

    async def execute_tool(self, tool_name: str, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a tool with given input"""
        tool = tool_registry.get_tool(tool_name)
        if not tool:
            return {
                'error': f"Tool '{tool_name}' not found. Available tools: {tool_registry.list_tools()}"
            }

        # Validate input
        validation_result = await tool.validate_input(input_data)
        if not validation_result.result:
            return {
                'error': f"Input validation failed: {validation_result.message}"
            }

        # Execute tool
        from core.tool import ToolUseContext
        context = ToolUseContext()
        try:
            result = None
            async for chunk in tool.call(input_data, context):
                if chunk.get('type') == 'result':
                    result = chunk['data']
                    break

            if result:
                return {
                    'success': True,
                    'result': result,
                    'assistant_response': tool.render_result_for_assistant(result)
                }
            else:
                return {
                    'error': "Tool execution did not return a result"
                }

        except Exception as e:
            return {
                'error': f"Tool execution failed: {str(e)}"
            }

    async def list_tools(self) -> Dict[str, Any]:
        """List all available tools"""
        tools = []
        for tool_name in tool_registry.list_tools():
            tool = tool_registry.get_tool(tool_name)
            if tool:
                tools.append({
                    'name': tool.name,
                    'description': await tool.description(),
                    'read_only': tool.is_read_only()
                })

        return {
            'tools': tools,
            'count': len(tools)
        }


def create_parser() -> argparse.ArgumentParser:
    """Create command line argument parser"""
    parser = argparse.ArgumentParser(
        description='OpenClaudeCode - Simplified Python implementation of Claude Code',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    subparsers = parser.add_subparsers(dest='command', help='Command to execute')

    # Execute tool command
    execute_parser = subparsers.add_parser('execute', help='Execute a tool')
    execute_parser.add_argument('tool', help='Tool name to execute')
    execute_parser.add_argument('--input', required=True, help='JSON input for the tool')

    # List tools command
    list_parser = subparsers.add_parser('list-tools', help='List available tools')


    return parser


async def main():
    """Main entry point"""
    parser = create_parser()
    args = parser.parse_args()

    app = OpenClaudeCode()

    if args.command == 'execute':
        try:
            input_data = json.loads(args.input)
        except json.JSONDecodeError:
            print(f"Error: Invalid JSON input: {args.input}")
            sys.exit(1)

        result = await app.execute_tool(args.tool, input_data)
        print(json.dumps(result, indent=2))

    elif args.command == 'list-tools':
        result = await app.list_tools()
        print(json.dumps(result, indent=2))


    else:
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    asyncio.run(main())