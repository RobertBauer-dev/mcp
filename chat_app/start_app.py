#!/usr/bin/env python3
"""
MCP Chat App Startup Script

This script can start both the backend and frontend services.
"""

import subprocess
import sys
import os
import time
import signal
from pathlib import Path

def print_banner():
    """Print the application banner."""
    print("=" * 60)
    print("🤖 MCP Chat App - Streamlit + FastAPI + Gemini Flash 2.0")
    print("=" * 60)
    print()

def check_dependencies():
    """Check if required dependencies are installed."""
    required_packages = [
        "streamlit", "fastapi", "uvicorn", "google-generativeai"
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace("-", "_"))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nInstall them with: pip install -r requirements.txt")
        return False
    
    print("✅ All required packages are installed")
    return True

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_file = Path(".env")
    
    if not env_file.exists():
        print("⚠️  .env file not found")
        print("   Copy env_template.txt to .env and add your GOOGLE_API_KEY")
        return False
    
    # Check if GOOGLE_API_KEY is set
    with open(env_file, 'r') as f:
        content = f.read()
        if "GOOGLE_API_KEY=your_gemini_api_key_here" in content:
            print("⚠️  Please set your GOOGLE_API_KEY in .env file")
            return False
    
    print("✅ Environment configuration looks good")
    return True

def start_backend():
    """Start the FastAPI backend server."""
    print("🚀 Starting FastAPI Backend...")
    
    try:
        # Start backend in a subprocess
        backend_process = subprocess.Popen([
            sys.executable, "run_backend.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a bit for backend to start
        time.sleep(3)
        
        # Check if backend is running
        if backend_process.poll() is None:
            print("✅ Backend started successfully")
            return backend_process
        else:
            print("❌ Backend failed to start")
            return None
    
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_frontend():
    """Start the Streamlit frontend."""
    print("🎨 Starting Streamlit Frontend...")
    
    try:
        # Start frontend in a subprocess
        frontend_process = subprocess.Popen([
            sys.executable, "run_frontend.py"
        ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # Wait a bit for frontend to start
        time.sleep(3)
        
        # Check if frontend is running
        if frontend_process.poll() is None:
            print("✅ Frontend started successfully")
            return frontend_process
        else:
            print("❌ Frontend failed to start")
            return None
    
    except Exception as e:
        print(f"❌ Error starting frontend: {e}")
        return None

def main():
    """Main startup function."""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        print("\nPlease fix the environment configuration and try again.")
        sys.exit(1)
    
    print("\n🚀 Starting MCP Chat App...")
    print()
    
    # Start backend
    backend_process = start_backend()
    if not backend_process:
        print("❌ Failed to start backend. Exiting.")
        sys.exit(1)
    
    # Start frontend
    frontend_process = start_frontend()
    if not frontend_process:
        print("❌ Failed to start frontend. Stopping backend...")
        backend_process.terminate()
        sys.exit(1)
    
    print("\n🎉 MCP Chat App is running!")
    print("\n📍 Access your application:")
    print("   Frontend: http://localhost:8501")
    print("   Backend:  http://localhost:8000")
    print("   API Docs: http://localhost:8000/docs")
    print("\n💡 Press Ctrl+C to stop all services")
    print()
    
    try:
        # Keep the script running and monitor processes
        while True:
            time.sleep(1)
            
            # Check if processes are still running
            if backend_process.poll() is not None:
                print("❌ Backend process stopped unexpectedly")
                break
            
            if frontend_process.poll() is not None:
                print("❌ Frontend process stopped unexpectedly")
                break
    
    except KeyboardInterrupt:
        print("\n👋 Shutting down MCP Chat App...")
    
    finally:
        # Clean up processes
        print("🛑 Stopping services...")
        
        if backend_process and backend_process.poll() is None:
            backend_process.terminate()
            backend_process.wait()
            print("✅ Backend stopped")
        
        if frontend_process and frontend_process.poll() is None:
            frontend_process.terminate()
            frontend_process.wait()
            print("✅ Frontend stopped")
        
        print("👋 MCP Chat App stopped successfully")

if __name__ == "__main__":
    main()
