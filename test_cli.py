#!/usr/bin/env python3
"""
Test script for OpenClaudeCode
"""
import asyncio
import json
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import OpenClaudeCode


async def test_list_tools():
    """Test listing available tools"""
    print("Testing tool listing...")
    app = OpenClaudeCode()
    result = await app.list_tools()
    print("Available tools:")
    for tool in result['tools']:
        print(f"  - {tool['name']}: {tool['description']} (read-only: {tool['read_only']})")
    print(f"Total tools: {result['count']}")


async def test_file_read():
    """Test file reading tool"""
    print("\nTesting file read tool...")
    app = OpenClaudeCode()

    # Test reading this file
    input_data = {
        'file_path': __file__,
        'offset': 1,
        'limit': 5
    }

    result = await app.execute_tool('View', input_data)
    print("File read result:")
    print(json.dumps(result, indent=2))


async def test_grep_tool():
    """Test grep tool"""
    print("\nTesting grep tool...")
    app = OpenClaudeCode()

    # Test searching for 'def' in this file
    input_data = {
        'pattern': 'def',
        'file_path': __file__,
        'max_matches': 3
    }

    result = await app.execute_tool('Grep', input_data)
    print("Grep result:")
    print(json.dumps(result, indent=2))


async def test_task_tool():
    """Test task tool"""
    print("\nTesting task tool...")
    app = OpenClaudeCode()

    input_data = {
        'description': 'Test task',
        'prompt': 'This is a test task',
        'subagent_type': 'general-purpose'
    }

    result = await app.execute_tool('Task', input_data)
    print("Task result:")
    print(json.dumps(result, indent=2))


async def main():
    """Run all tests"""
    try:
        await test_list_tools()
        await test_file_read()
        await test_grep_tool()
        await test_task_tool()
        print("\nAll tests completed successfully!")
    except Exception as e:
        print(f"Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())