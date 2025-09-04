#!/usr/bin/env python3
"""
Backend Launcher Script

This script starts the FastAPI backend server for the MCP Chat App.
"""

import uvicorn
import os
from dotenv import load_dotenv

def main():
    """Start the FastAPI backend server."""
    # Load environment variables
    load_dotenv()
    
    # Configuration
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    
    print("🚀 Starting MCP Chat App Backend...")
    print(f"📍 Server will be available at: http://{host}:{port}")
    print(f"📚 API documentation: http://{host}:{port}/docs")
    print(f"🔍 Health check: http://{host}:{port}/health")
    print("=" * 50)
    
    # Start server
    uvicorn.run(
        "backend.main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )

if __name__ == "__main__":
    main()
