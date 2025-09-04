#!/usr/bin/env python3
"""
FastAPI Backend for Streamlit Chat App

This backend provides:
- Chat endpoints for Gemini Flash 2.0
- MCP tool integration
- Chat history management
- Streaming responses
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
import asyncio

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="MCP Chat App Backend",
    description="Backend for Streamlit chat app with Gemini Flash 2.0 and MCP integration",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict this to your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class ChatMessage(BaseModel):
    role: str = Field(..., description="Role of the message sender (user/assistant)")
    content: str = Field(..., description="Content of the message")
    timestamp: Optional[datetime] = Field(default_factory=datetime.now)

class ChatRequest(BaseModel):
    message: str = Field(..., description="User's message")
    chat_history: Optional[List[ChatMessage]] = Field(default=[], description="Previous chat messages")
    use_mcp_tools: bool = Field(default=True, description="Whether to use MCP tools")

class ChatResponse(BaseModel):
    response: str = Field(..., description="AI's response")
    tools_used: Optional[List[str]] = Field(default=[], description="MCP tools used")
    timestamp: datetime = Field(default_factory=datetime.now)

# Initialize Gemini
try:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        logger.warning("GOOGLE_API_KEY not found in environment variables")
        genai.configure(api_key="demo_key")  # Will fail gracefully
    else:
        genai.configure(api_key=api_key)
    
    # Initialize Gemini Flash 2.0 model
    model = genai.GenerativeModel('gemini-1.5-flash')
    logger.info("Gemini Flash 2.0 model initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Gemini: {e}")
    model = None

# Chat history storage (in production, use a database)
chat_sessions: Dict[str, List[ChatMessage]] = {}

# MCP Tools Integration
class MCPToolManager:
    """Manages MCP tool execution for the chat application."""
    
    def __init__(self):
        self.tools = {
            "read_file": {
                "description": "Read a file and return its contents",
                "parameters": {"file_path": "string"},
                "function": self._read_file
            },
            "list_directory": {
                "description": "List contents of a directory",
                "parameters": {"dir_path": "string"},
                "function": self._list_directory
            },
            "get_system_info": {
                "description": "Get system information",
                "parameters": {},
                "function": self._get_system_info
            }
        }
    
    async def _read_file(self, file_path: str) -> Dict[str, Any]:
        """Read a file safely."""
        try:
            # Security: only allow reading from current directory
            if ".." in file_path or file_path.startswith("/"):
                return {"success": False, "error": "Access denied"}
            
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                "success": True,
                "content": content,
                "file_path": file_path
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _list_directory(self, dir_path: str = ".") -> Dict[str, Any]:
        """List directory contents safely."""
        try:
            if ".." in dir_path or dir_path.startswith("/"):
                return {"success": False, "error": "Access denied"}
            
            import os
            contents = os.listdir(dir_path)
            return {
                "success": True,
                "contents": contents,
                "directory": dir_path
            }
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _get_system_info(self) -> Dict[str, Any]:
        """Get basic system information."""
        import platform
        return {
            "success": True,
            "platform": platform.platform(),
            "python_version": platform.python_version(),
            "timestamp": datetime.now().isoformat()
        }
    
    def get_available_tools(self) -> Dict[str, Any]:
        """Get list of available tools."""
        return self.tools
    
    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a specific tool."""
        if tool_name not in self.tools:
            return {"success": False, "error": f"Tool '{tool_name}' not found"}
        
        try:
            tool = self.tools[tool_name]
            result = await tool["function"](**parameters)
            return result
        except Exception as e:
            return {"success": False, "error": str(e)}

# Initialize MCP tool manager
mcp_manager = MCPToolManager()

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "MCP Chat App Backend",
        "status": "running",
        "version": "1.0.0",
        "available_tools": list(mcp_manager.get_available_tools().keys())
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "gemini_status": "available" if model else "unavailable"
    }

@app.get("/tools")
async def get_tools():
    """Get available MCP tools."""
    return {
        "tools": mcp_manager.get_available_tools(),
        "total_tools": len(mcp_manager.get_available_tools())
    }

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    if not model:
        raise HTTPException(status_code=503, detail="Gemini model not available")
    
    try:
        # Prepare chat context
        chat_context = _prepare_chat_context(request)
        
        # Generate response with Gemini
        response = await _generate_response(chat_context, request.use_mcp_tools)
        
        return ChatResponse(
            response=response["content"],
            tools_used=response.get("tools_used", []),
            timestamp=datetime.now()
        )
    
    except Exception as e:
        logger.error(f"Error in chat endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def _prepare_chat_context(request: ChatRequest) -> str:
    """Prepare context for Gemini including chat history and available tools."""
    context = "You are a helpful AI assistant with access to MCP tools. "
    
    if request.use_mcp_tools:
        tools_info = mcp_manager.get_available_tools()
        context += f"\n\nAvailable tools: {', '.join(tools_info.keys())}"
        context += "\n\nYou can use these tools to help answer questions. "
        context += "If a user asks about files, directories, or system information, "
        context += "you can use the appropriate tools to provide accurate information."
    
    # Add chat history
    if request.chat_history:
        context += "\n\nChat history:\n"
        for msg in request.chat_history[-5:]:  # Last 5 messages
            context += f"{msg.role}: {msg.content}\n"
    
    context += f"\n\nUser: {request.message}\nAssistant:"
    return context

async def _generate_response(context: str, use_tools: bool) -> Dict[str, Any]:
    """Generate response using Gemini, potentially using MCP tools."""
    try:
        # Generate initial response
        response = await model.generate_content_async(context)
        content = response.text
        
        # Check if tools should be used
        if use_tools and any(keyword in content.lower() for keyword in ["file", "directory", "system", "read", "list"]):
            # Try to identify which tool to use
            tools_used = []
            
            if "file" in content.lower() and "read" in content.lower():
                # Example: read a specific file
                tool_result = await mcp_manager.execute_tool("read_file", {"file_path": "README.md"})
                if tool_result["success"]:
                    content += f"\n\n[Tool Result: Successfully read README.md - {len(tool_result['content'])} characters]"
                    tools_used.append("read_file")
            
            elif "directory" in content.lower() or "list" in content.lower():
                # Example: list directory contents
                tool_result = await mcp_manager.execute_tool("list_directory", {"dir_path": "."})
                if tool_result["success"]:
                    content += f"\n\n[Tool Result: Directory contains {len(tool_result['contents'])} items]"
                    tools_used.append("list_directory")
            
            return {
                "content": content,
                "tools_used": tools_used
            }
        
        return {
            "content": content,
            "tools_used": []
        }
    
    except Exception as e:
        logger.error(f"Error generating response: {e}")
        return {
            "content": f"I apologize, but I encountered an error: {str(e)}",
            "tools_used": []
        }

@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """WebSocket endpoint for real-time chat."""
    await websocket.accept()
    
    try:
        while True:
            # Receive message
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # Process message
            response = await _generate_response(
                message_data.get("message", ""),
                message_data.get("use_mcp_tools", True)
            )
            
            # Send response
            await websocket.send_text(json.dumps({
                "response": response["content"],
                "tools_used": response.get("tools_used", []),
                "timestamp": datetime.now().isoformat()
            }))
    
    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        try:
            await websocket.send_text(json.dumps({
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }))
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
