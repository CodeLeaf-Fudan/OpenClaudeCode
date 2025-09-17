"""
File Read Tool implementation
"""
import os
import pathlib
from typing import Dict, Any, AsyncGenerator, Optional
from core.tool import Tool, ToolUseContext, ValidationResult, SimpleTool
import aiofiles


class FileReadTool(SimpleTool):
    """Tool for reading files"""

    def __init__(self):
        super().__init__(
            name="View",
            description="Read the contents of a file",
            prompt="Use this tool to read file contents. Specify file_path with absolute path.",
            is_read_only=True
        )
        self.max_output_size = 0.25 * 1024 * 1024  # 0.25MB

    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        file_path = input_data.get('file_path', '')
        return not self._has_read_permission(file_path)

    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        file_path = input_data.get('file_path')
        if not file_path:
            return ValidationResult(False, "file_path is required")

        full_path = self._normalize_file_path(file_path)

        if not os.path.exists(full_path):
            return ValidationResult(False, f"File does not exist: {full_path}")

        if not os.path.isfile(full_path):
            return ValidationResult(False, f"Path is not a file: {full_path}")

        # Check file size
        file_size = os.path.getsize(full_path)
        if file_size > self.max_output_size:
            offset = input_data.get('offset')
            limit = input_data.get('limit')
            if not offset and not limit:
                return ValidationResult(
                    False,
                    f"File too large ({file_size} bytes). Use offset and limit parameters."
                )

        return ValidationResult(True)

    async def call(self, input_data: Dict[str, Any], context: ToolUseContext) -> AsyncGenerator[Dict[str, Any], None]:
        file_path = input_data['file_path']
        offset = input_data.get('offset', 1)
        limit = input_data.get('limit')

        full_path = self._normalize_file_path(file_path)

        try:
            content = await self._read_file_content(full_path, offset, limit)

            result = {
                'type': 'text',
                'file': {
                    'file_path': file_path,
                    'content': content,
                    'start_line': offset,
                    'total_lines': await self._count_file_lines(full_path)
                }
            }

            yield {
                'type': 'result',
                'data': result,
                'resultForAssistant': self.render_result_for_assistant(result)
            }

        except Exception as e:
            yield {
                'type': 'error',
                'data': {
                    'error': str(e),
                    'file_path': file_path
                }
            }

    def render_result_for_assistant(self, output: Any) -> str:
        if output['type'] == 'text':
            file_info = output['file']
            return f"File: {file_info['file_path']}\nContent:\n{file_info['content']}"
        return str(output)

    def _has_read_permission(self, file_path: str) -> bool:
        """Check if we have read permission for the file"""
        try:
            full_path = self._normalize_file_path(file_path)
            return os.access(full_path, os.R_OK)
        except:
            return False

    def _normalize_file_path(self, file_path: str) -> str:
        """Normalize file path to absolute path"""
        if os.path.isabs(file_path):
            return file_path
        return os.path.abspath(file_path)

    async def _read_file_content(self, file_path: str, offset: int = 1, limit: Optional[int] = None) -> str:
        """Read file content with optional offset and limit"""
        line_offset = max(0, offset - 1)  # Convert to 0-based index

        async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
            lines = []
            current_line = 0

            async for line in f:
                if current_line >= line_offset:
                    if limit is None or len(lines) < limit:
                        lines.append(line)
                    else:
                        break
                current_line += 1

        return ''.join(lines)

    async def _count_file_lines(self, file_path: str) -> int:
        """Count total lines in file"""
        count = 0
        async with aiofiles.open(file_path, 'r', encoding='utf-8') as f:
            async for _ in f:
                count += 1
        return count