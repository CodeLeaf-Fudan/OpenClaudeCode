"""
Bash Tool implementation
"""
import asyncio
import shlex
from typing import Dict, Any, AsyncGenerator, Optional
from core.tool import Tool, ToolUseContext, ValidationResult, SimpleTool


class BashTool(SimpleTool):
    """Tool for executing bash commands"""

    def __init__(self):
        super().__init__(
            name="Bash",
            description="Execute bash commands",
            prompt="Use this tool to execute bash commands in the current directory.",
            is_read_only=False
        )

    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        return True  # Always needs permissions for command execution

    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        command = input_data.get('command')
        if not command:
            return ValidationResult(False, "command is required")

        # Basic security validation
        if self._is_dangerous_command(command):
            return ValidationResult(
                False,
                "Command appears to be dangerous and requires explicit approval"
            )

        return ValidationResult(True)

    async def call(self, input_data: Dict[str, Any], context: ToolUseContext) -> AsyncGenerator[Dict[str, Any], None]:
        command = input_data['command']
        timeout = input_data.get('timeout', 30000)  # Default 30 seconds

        try:
            result = await self._execute_command(command, timeout)

            yield {
                'type': 'result',
                'data': result,
                'resultForAssistant': self.render_result_for_assistant(result)
            }

        except asyncio.TimeoutError:
            yield {
                'type': 'error',
                'data': {
                    'error': f"Command timed out after {timeout}ms",
                    'command': command
                }
            }
        except Exception as e:
            yield {
                'type': 'error',
                'data': {
                    'error': str(e),
                    'command': command
                }
            }

    def render_result_for_assistant(self, output: Any) -> str:
        if isinstance(output, dict) and 'stdout' in output:
            result = f"Command executed. Exit code: {output.get('exit_code', 0)}"
            if output.get('stdout'):
                result += f"\nStdout:\n{output['stdout']}"
            if output.get('stderr'):
                result += f"\nStderr:\n{output['stderr']}"
            return result
        return str(output)

    def _is_dangerous_command(self, command: str) -> bool:
        """Check if command appears dangerous"""
        dangerous_patterns = [
            'rm -rf',
            'chmod 777',
            'dd if=',
            'mkfs',
            'fdisk',
            ':(){:|:&};:',  # Fork bomb
            '> /dev/sda',
            'mv / /dev/null',
        ]

        command_lower = command.lower()
        return any(pattern in command_lower for pattern in dangerous_patterns)

    async def _execute_command(self, command: str, timeout_ms: int) -> Dict[str, Any]:
        """Execute bash command with timeout"""
        # Use shell=True for proper bash execution but with proper escaping
        safe_command = f"bash -c {shlex.quote(command)}"

        process = await asyncio.create_subprocess_shell(
            safe_command,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            shell=True
        )

        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=timeout_ms / 1000.0  # Convert to seconds
            )

            return {
                'exit_code': process.returncode,
                'stdout': stdout.decode('utf-8', errors='replace') if stdout else '',
                'stderr': stderr.decode('utf-8', errors='replace') if stderr else ''
            }

        except asyncio.TimeoutError:
            # Try to terminate the process
            try:
                process.terminate()
                await asyncio.sleep(1)
                if process.returncode is None:
                    process.kill()
            except:
                pass
            raise