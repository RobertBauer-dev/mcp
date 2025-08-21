#!/usr/bin/env python3
"""
MCP Learning Server

This is a basic MCP server implementation that demonstrates:
- Server initialization
- Tool registration
- Resource management
- Client communication
"""

import asyncio
import json
import logging
from typing import Any, Dict, List, Optional
from pathlib import Path

# Import our custom tools
from tools.file_tools import file_tools
from tools.system_tools import system_tools

# Set up logging for learning purposes
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class MCPServer:
    """
    Basic MCP Server Implementation
    
    This class demonstrates the core concepts of an MCP server:
    1. Tool registration and management
    2. Resource handling
    3. Client communication
    4. Error handling
    """
    
    def __init__(self):
        """Initialize the MCP server with basic configuration."""
        self.tools: Dict[str, Any] = {}
        self.resources: Dict[str, Any] = {}
        self.clients: List[Any] = []
        
        logger.info("MCP Server initialized")
        logger.info("Available tools: %s", list(self.tools.keys()))
    
    async def start(self):
        """Start the MCP server and listen for connections."""
        logger.info("Starting MCP Server...")
        
        # In a real implementation, this would set up network connections
        # For learning purposes, we'll simulate the server running
        logger.info("MCP Server is running and ready to accept connections")
        
        # Keep the server running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            logger.info("Shutting down MCP Server...")
    
    def register_tool(self, name: str, tool_function: callable, description: str = ""):
        """
        Register a new tool that AI models can use.
        
        Args:
            name: Unique name for the tool
            tool_function: The function to execute when tool is called
            description: Human-readable description of what the tool does
        """
        self.tools[name] = {
            "function": tool_function,
            "description": description,
            "name": name
        }
        logger.info(f"Registered tool: {name} - {description}")
    
    def get_tools(self) -> Dict[str, Any]:
        """Get all registered tools."""
        return self.tools
    
    async def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Any:
        """
        Execute a registered tool with given arguments.
        
        Args:
            tool_name: Name of the tool to execute
            arguments: Arguments to pass to the tool
            
        Returns:
            Result of tool execution
        """
        if tool_name not in self.tools:
            raise ValueError(f"Tool '{tool_name}' not found")
        
        tool = self.tools[tool_name]
        logger.info(f"Executing tool: {tool_name} with args: {arguments}")
        
        try:
            # Execute the tool function
            if asyncio.iscoroutinefunction(tool["function"]):
                result = await tool["function"](**arguments)
            else:
                result = tool["function"](**arguments)
            
            logger.info(f"Tool {tool_name} executed successfully")
            return result
            
        except Exception as e:
            logger.error(f"Error executing tool {tool_name}: {e}")
            raise

# Example tool functions for learning
async def hello_world(name: str = "World") -> str:
    """A simple tool that returns a greeting."""
    return f"Hello, {name}! Welcome to MCP!"

def get_server_info() -> Dict[str, Any]:
    """A tool that returns server information."""
    return {
        "server_name": "MCP Learning Server",
        "version": "1.0.0",
        "status": "running",
        "tools_count": len(server.tools)
    }

# Create and configure the server
server = MCPServer()

# Register basic example tools
server.register_tool(
    "hello_world",
    hello_world,
    "Returns a greeting message with the given name"
)

server.register_tool(
    "get_server_info",
    get_server_info,
    "Returns information about the MCP server"
)

# Register file tools
server.register_tool(
    "read_file",
    file_tools.read_file,
    "Read a file and return its contents with metadata"
)

server.register_tool(
    "write_file",
    file_tools.write_file,
    "Write content to a file, creating directories if needed"
)

server.register_tool(
    "list_directory",
    file_tools.list_directory,
    "List contents of a directory with file information"
)

server.register_tool(
    "get_file_info",
    file_tools.get_file_info,
    "Get detailed information about a file or directory"
)

# Register system tools
server.register_tool(
    "execute_command",
    system_tools.execute_command,
    "Execute a system command safely (with restrictions)"
)

server.register_tool(
    "get_system_info",
    system_tools.get_system_info,
    "Get comprehensive system information"
)

server.register_tool(
    "get_process_info",
    system_tools.get_process_info,
    "Get information about running processes"
)

server.register_tool(
    "get_disk_usage",
    system_tools.get_disk_usage,
    "Get disk usage information for a path"
)

server.register_tool(
    "get_memory_info",
    system_tools.get_memory_info,
    "Get memory usage information"
)

async def main():
    """Main function to run the MCP server."""
    logger.info("=== MCP Learning Server ===")
    logger.info("This server demonstrates basic MCP concepts")
    
    # Show registered tools
    tools = server.get_tools()
    logger.info(f"Registered {len(tools)} tools:")
    for name, tool in tools.items():
        logger.info(f"  - {name}: {tool['description']}")
    
    # Start the server
    await server.start()

if __name__ == "__main__":
    # Run the server
    asyncio.run(main())
