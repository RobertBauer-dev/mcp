#!/usr/bin/env python3
"""
Frontend Launcher Script

This script starts the Streamlit frontend for the MCP Chat App.
"""

import subprocess
import sys
import os
from dotenv import load_dotenv

def main():
    """Start the Streamlit frontend application."""
    # Load environment variables
    load_dotenv()
    
    # Configuration
    port = os.getenv("STREAMLIT_PORT", "8501")
    host = os.getenv("STREAMLIT_HOST", "localhost")
    
    print("🎨 Starting MCP Chat App Frontend...")
    print(f"📍 Streamlit will be available at: http://{host}:{port}")
    print(f"🔗 Backend URL: {os.getenv('BACKEND_URL', 'http://localhost:8000')}")
    print("=" * 50)
    
    # Set Streamlit configuration
    env = os.environ.copy()
    env["STREAMLIT_SERVER_PORT"] = port
    env["STREAMLIT_SERVER_ADDRESS"] = host
    
    try:
        # Start Streamlit
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "frontend/app.py",
            "--server.port", port,
            "--server.address", host
        ], env=env, check=True)
    
    except KeyboardInterrupt:
        print("\n👋 Frontend stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error starting Streamlit: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
