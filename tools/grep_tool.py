"""
Grep Tool implementation
"""
import os
import re
from typing import Dict, Any, AsyncGenerator, List, Optional
from core.tool import Tool, ToolUseContext, ValidationResult, SimpleTool
import aiofiles


class GrepTool(SimpleTool):
    """Tool for searching files using grep-like functionality"""

    def __init__(self):
        super().__init__(
            name="Grep",
            description="Search for patterns in files",
            prompt="Use this tool to search for patterns in files using regex patterns.",
            is_read_only=True
        )

    def needs_permissions(self, input_data: Dict[str, Any]) -> bool:
        pattern = input_data.get('pattern', '')
        file_path = input_data.get('file_path', '')
        return not self._has_read_permission(file_path)

    async def validate_input(self, input_data: Dict[str, Any], context: Optional[ToolUseContext] = None) -> ValidationResult:
        pattern = input_data.get('pattern')
        file_path = input_data.get('file_path')

        if not pattern:
            return ValidationResult(False, "pattern is required")

        if not file_path:
            return ValidationResult(False, "file_path is required")

        full_path = self._normalize_file_path(file_path)

        if not os.path.exists(full_path):
            return ValidationResult(False, f"File does not exist: {full_path}")

        # Validate regex pattern
        try:
            re.compile(pattern)
        except re.error as e:
            return ValidationResult(False, f"Invalid regex pattern: {e}")

        return ValidationResult(True)

    async def call(self, input_data: Dict[str, Any], context: ToolUseContext) -> AsyncGenerator[Dict[str, Any], None]:
        pattern = input_data['pattern']
        file_path = input_data['file_path']
        max_matches = input_data.get('max_matches', 50)

        full_path = self._normalize_file_path(file_path)

        try:
            matches = await self._search_file(full_path, pattern, max_matches)

            result = {
                'pattern': pattern,
                'file_path': file_path,
                'matches': matches,
                'total_matches': len(matches)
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
                    'pattern': pattern,
                    'file_path': file_path
                }
            }

    def render_result_for_assistant(self, output: Any) -> str:
        if isinstance(output, dict) and 'matches' in output:
            result = f"Pattern '{output['pattern']}' found {output['total_matches']} matches in {output['file_path']}:"
            for i, match in enumerate(output['matches'], 1):
                result += f"\n{i}. Line {match['line_number']}: {match['line_content'].strip()}"
            return result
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

    async def _search_file(self, file_path: str, pattern: str, max_matches: int) -> List[Dict[str, Any]]:
        """Search file for pattern matches"""
        compiled_pattern = re.compile(pattern)
        matches = []

        async with aiofiles.open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            line_number = 1
            async for line in f:
                if compiled_pattern.search(line):
                    matches.append({
                        'line_number': line_number,
                        'line_content': line,
                        'match_position': compiled_pattern.search(line).span()
                    })

                    if len(matches) >= max_matches:
                        break

                line_number += 1

        return matches