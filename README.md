# OpenClaudeCode

A simplified Python implementation of Claude Code based on the Kode project. This implementation removes all CLI dependencies and provides a pure Python parameter-based interface.

## Features

- **Core Tools**: File reading, bash command execution, grep-like searching
- **Sub-Agents**: Task delegation to specialized agents
- **Python Native**: Pure Python implementation with no CLI dependencies
- **Parameter-Based**: All functionality accessible through Python parameters and method calls

## Installation

```bash
cd OpenClaudeCode
pip install -e .
```

## Usage

### Basic Usage

```python
from OpenClaudeCode.main import OpenClaudeCode
import asyncio

async def main():
    app = OpenClaudeCode()

    # List available tools
    tools = await app.list_tools()
    print(f"Available tools: {[t['name'] for t in tools['tools']]}")

    # Execute a file read
    result = await app.execute_tool('View', {
        'file_path': 'test.txt',
        'offset': 1,
        'limit': 10
    })
    print(result)

asyncio.run(main())
```


### Command Line Interface

```bash
# List available tools
python -m main list-tools

# Execute a tool
python -m main execute View --input '{"file_path": "test.txt", "offset": 1, "limit": 5}'

# Execute grep search
python -m main execute Grep --input '{"pattern": "def", "file_path": "main.py", "max_matches": 3}'

# Launch a sub-agent
python -m main execute Task --input '{"description": "Code review", "prompt": "Review this code", "subagent_type": "general-purpose"}'

```

## Available Tools

### View (FileReadTool)
Read file contents with support for offset and limit.

```python
{
    "file_path": "path/to/file.txt",
    "offset": 1,      # Optional: starting line number
    "limit": 10       # Optional: number of lines to read
}
```

### Bash (BashTool)
Execute bash commands with timeout support.

```python
{
    "command": "ls -la",
    "timeout": 30000  # Optional: timeout in milliseconds
}
```

### Grep (GrepTool)
Search for patterns in files using regex.

```python
{
    "pattern": "def.*",
    "file_path": "main.py",
    "max_matches": 10  # Optional: maximum matches to return
}
```

### Task (TaskTool)
Launch sub-agents for specialized tasks.

```python
{
    "description": "Task description",
    "prompt": "Detailed task instructions",
    "subagent_type": "general-purpose"  # Optional
}
```

## Architecture

### Core Components

- **Tool Interface**: Base `Tool` class with standardized interface
- **Tool Registry**: Central registry for managing all available tools
- **Agent Manager**: Handles sub-agent configuration and execution
- **Parameter-Based API**: All functionality accessible through method calls

### Directory Structure

```
OpenClaudeCode/
├── core/
│   ├── tool.py          # Base tool interface
│   └── registry.py      # Tool registry
├── tools/
│   ├── file_read_tool.py
│   ├── bash_tool.py
│   ├── grep_tool.py
│   └── task_tool.py
├── agents/
│   └── manager.py       # Agent management
├── main.py              # Main application
├── test_cli.py          # Test script
├── setup.py
└── requirements.txt
```

## Development

### Adding New Tools

1. Create a new tool class in `tools/` directory
2. Implement the `Tool` interface
3. Register the tool in `main.py` setup_tools() method

### Adding New Agents

1. Add agent configuration in `agents/manager.py`
2. Define available tools and description
3. The agent will be automatically available through the Task tool

### Testing

```bash
python test_cli.py
```

## License

Apache 2.0 License
