#!/usr/bin/env python3
"""
MCP Test Client

This script demonstrates how to interact with our MCP server
and test all the available tools.
"""

import asyncio
import json
import logging
from typing import Dict, Any

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MCPTestClient:
    """
    Test client for the MCP server.
    
    This class simulates how an AI model would interact with our MCP server.
    """
    
    def __init__(self, server):
        """
        Initialize the test client.
        
        Args:
            server: The MCP server instance to test
        """
        self.server = server
        logger.info("MCP Test Client initialized")
    
    async def test_basic_tools(self):
        """Test the basic tools (hello_world, get_server_info)."""
        logger.info("=== Testing Basic Tools ===")
        
        # Test hello_world tool
        logger.info("Testing hello_world tool...")
        result = await self.server.execute_tool("hello_world", {"name": "MCP Learner"})
        logger.info(f"hello_world result: {result}")
        
        # Test get_server_info tool
        logger.info("Testing get_server_info tool...")
        result = await self.server.execute_tool("get_server_info", {})
        logger.info(f"get_server_info result: {result}")
    
    async def test_file_tools(self):
        """Test the file operation tools."""
        logger.info("=== Testing File Tools ===")
        
        # Test list_directory tool
        logger.info("Testing list_directory tool...")
        result = await self.server.execute_tool("list_directory", {"dir_path": "."})
        logger.info(f"list_directory result: {json.dumps(result, indent=2)}")
        
        # Test write_file tool
        logger.info("Testing write_file tool...")
        test_content = "Hello from MCP Test Client!\nThis is a test file created by our MCP server."
        result = await self.server.execute_tool("write_file", {
            "file_path": "test_output.txt",
            "content": test_content
        })
        logger.info(f"write_file result: {json.dumps(result, indent=2)}")
        
        # Test read_file tool
        logger.info("Testing read_file tool...")
        result = await self.server.execute_tool("read_file", {"file_path": "test_output.txt"})
        logger.info(f"read_file result: {json.dumps(result, indent=2)}")
        
        # Test get_file_info tool
        logger.info("Testing get_file_info tool...")
        result = await self.server.execute_tool("get_file_info", {"file_path": "test_output.txt"})
        logger.info(f"get_file_info result: {json.dumps(result, indent=2)}")
    
    async def test_system_tools(self):
        """Test the system operation tools."""
        logger.info("=== Testing System Tools ===")
        
        # Test get_system_info tool
        logger.info("Testing get_system_info tool...")
        result = await self.server.execute_tool("get_system_info", {})
        logger.info(f"get_system_info result: {json.dumps(result, indent=2)}")
        
        # Test execute_command tool
        logger.info("Testing execute_command tool...")
        result = await self.server.execute_tool("execute_command", {"command": "pwd"})
        logger.info(f"execute_command (pwd) result: {json.dumps(result, indent=2)}")
        
        # Test get_disk_usage tool
        logger.info("Testing get_disk_usage tool...")
        result = await self.server.execute_tool("get_disk_usage", {"path": "."})
        logger.info(f"get_disk_usage result: {json.dumps(result, indent=2)}")
        
        # Test get_memory_info tool
        logger.info("Testing get_memory_info tool...")
        result = await self.server.execute_tool("get_memory_info", {})
        logger.info(f"get_memory_info result: {json.dumps(result, indent=2)}")
    
    async def test_error_handling(self):
        """Test error handling scenarios."""
        logger.info("=== Testing Error Handling ===")
        
        # Test non-existent tool
        logger.info("Testing non-existent tool...")
        try:
            result = await self.server.execute_tool("non_existent_tool", {})
            logger.info(f"non_existent_tool result: {result}")
        except Exception as e:
            logger.info(f"Expected error for non_existent_tool: {e}")
        
        # Test file not found
        logger.info("Testing read_file with non-existent file...")
        result = await self.server.execute_tool("read_file", {"file_path": "non_existent_file.txt"})
        logger.info(f"read_file (non-existent) result: {json.dumps(result, indent=2)}")
        
        # Test restricted command
        logger.info("Testing restricted command...")
        result = await self.server.execute_tool("execute_command", {"command": "rm -rf /"})
        logger.info(f"execute_command (restricted) result: {json.dumps(result, indent=2)}")
    
    async def run_all_tests(self):
        """Run all test scenarios."""
        logger.info("Starting MCP Test Client...")
        
        try:
            await self.test_basic_tools()
            await self.test_file_tools()
            await self.test_system_tools()
            await self.test_error_handling()
            
            logger.info("=== All Tests Completed Successfully! ===")
            
        except Exception as e:
            logger.error(f"Test failed with error: {e}")
            raise

async def main():
    """Main function to run the test client."""
    # Import the server (this would normally be a separate process)
    import sys
    import os
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from server import server
    
    # Create test client
    client = MCPTestClient(server)
    
    # Run all tests
    await client.run_all_tests()

if __name__ == "__main__":
    # Run the test client
    asyncio.run(main())
