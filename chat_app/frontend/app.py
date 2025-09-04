#!/usr/bin/env python3
"""
Streamlit Frontend for MCP Chat App

This frontend provides:
- Beautiful chat interface
- Real-time chat with Gemini Flash 2.0
- MCP tool integration display
- Chat history management
- Responsive design
"""

import streamlit as st
import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Any
import os

# Page configuration
st.set_page_config(
    page_title="MCP Chat App",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .chat-message.user {
        background-color: #2E86AB;
        color: white;
        margin-left: 20%;
    }
    .chat-message.assistant {
        background-color: #A23B72;
        color: white;
        margin-right: 20%;
    }
    .chat-message.tool {
        background-color: #F18F01;
        color: white;
        margin-right: 20%;
        font-style: italic;
    }
    .stTextInput > div > div > input {
        border-radius: 25px;
    }
    .stButton > button {
        border-radius: 25px;
        background-color: #2E86AB;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
    }
    .stButton > button:hover {
        background-color: #1B5F7A;
    }
    .sidebar .sidebar-content {
        background-color: #f0f2f6;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

class ChatApp:
    """Main chat application class."""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize Streamlit session state variables."""
        if "messages" not in st.session_state:
            st.session_state.messages = []
        
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        if "use_mcp_tools" not in st.session_state:
            st.session_state.use_mcp_tools = True
        
        if "backend_status" not in st.session_state:
            st.session_state.backend_status = "unknown"
    
    def check_backend_health(self) -> bool:
        """Check if the backend is healthy."""
        try:
            response = requests.get(f"{BACKEND_URL}/health", timeout=5)
            if response.status_code == 200:
                st.session_state.backend_status = "healthy"
                return True
            else:
                st.session_state.backend_status = "unhealthy"
                return False
        except Exception as e:
            st.session_state.backend_status = "unreachable"
            return False
    
    def get_available_tools(self) -> Dict[str, Any]:
        """Get available MCP tools from backend."""
        try:
            response = requests.get(f"{BACKEND_URL}/tools", timeout=5)
            if response.status_code == 200:
                return response.json()
            else:
                return {"tools": {}, "total_tools": 0}
        except Exception:
            return {"tools": {}, "total_tools": 0}
    
    def send_message(self, message: str) -> Dict[str, Any]:
        """Send a message to the backend and get response."""
        try:
            payload = {
                "message": message,
                "chat_history": st.session_state.chat_history,
                "use_mcp_tools": st.session_state.use_mcp_tools
            }
            
            response = requests.post(
                f"{BACKEND_URL}/chat",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {
                    "response": f"Error: {response.status_code} - {response.text}",
                    "tools_used": [],
                    "timestamp": datetime.now().isoformat()
                }
        
        except Exception as e:
            return {
                "response": f"Connection error: {str(e)}",
                "tools_used": [],
                "timestamp": datetime.now().isoformat()
            }
    
    def add_message(self, role: str, content: str, tools_used: List[str] = None):
        """Add a message to the chat history."""
        timestamp = datetime.now()
        
        # Add to Streamlit messages for display
        st.session_state.messages.append({
            "role": role,
            "content": content,
            "timestamp": timestamp,
            "tools_used": tools_used or []
        })
        
        # Add to chat history for context
        st.session_state.chat_history.append({
            "role": role,
            "content": content,
            "timestamp": timestamp.isoformat()
        })
    
    def display_message(self, message: Dict[str, Any]):
        """Display a single message in the chat."""
        role = message["role"]
        content = message["content"]
        tools_used = message.get("tools_used", [])
        
        # Determine message class
        if role == "user":
            message_class = "user"
        elif role == "assistant":
            message_class = "assistant"
        else:
            message_class = "tool"
        
        # Display message
        with st.chat_message(role):
            st.markdown(f'<div class="chat-message {message_class}">', unsafe_allow_html=True)
            st.write(content)
            
            # Show tools used if any
            if tools_used:
                st.markdown(f"**Tools used:** {', '.join(tools_used)}")
            
            # Show timestamp
            timestamp = message.get("timestamp", datetime.now())
            if isinstance(timestamp, str):
                timestamp = datetime.fromisoformat(timestamp)
            st.caption(f"Sent at {timestamp.strftime('%H:%M:%S')}")
            st.markdown('</div>', unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render the sidebar with configuration options."""
        st.sidebar.title("🤖 MCP Chat App")
        st.sidebar.markdown("---")
        
        # Backend status
        st.sidebar.subheader("Backend Status")
        if st.session_state.backend_status == "healthy":
            st.sidebar.success("✅ Backend Connected")
        elif st.session_state.backend_status == "unhealthy":
            st.sidebar.error("❌ Backend Error")
        else:
            st.sidebar.warning("⚠️ Backend Unreachable")
        
        # MCP Tools toggle
        st.sidebar.markdown("---")
        st.sidebar.subheader("MCP Tools")
        use_tools = st.sidebar.checkbox(
            "Enable MCP Tools",
            value=st.session_state.use_mcp_tools,
            help="Allow AI to use MCP tools for file and system operations"
        )
        
        if use_tools != st.session_state.use_mcp_tools:
            st.session_state.use_mcp_tools = use_tools
            st.rerun()
        
        # Available tools
        if st.session_state.use_mcp_tools:
            tools_info = self.get_available_tools()
            if tools_info["total_tools"] > 0:
                st.sidebar.markdown("**Available Tools:**")
                for tool_name in tools_info["tools"].keys():
                    st.sidebar.code(tool_name)
        
        # Chat controls
        st.sidebar.markdown("---")
        st.sidebar.subheader("Chat Controls")
        
        if st.sidebar.button("Clear Chat History", type="secondary"):
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()
        
        # Export chat
        if st.session_state.messages:
            chat_data = {
                "messages": st.session_state.messages,
                "exported_at": datetime.now().isoformat(),
                "total_messages": len(st.session_state.messages)
            }
            
            st.sidebar.download_button(
                label="Export Chat",
                data=json.dumps(chat_data, indent=2, default=str),
                file_name=f"chat_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
        
        # App info
        st.sidebar.markdown("---")
        st.sidebar.subheader("About")
        st.sidebar.markdown("""
        **MCP Chat App** v1.0.0
        
        Built with:
        - Streamlit (Frontend)
        - FastAPI (Backend)
        - Gemini Flash 2.0 (AI)
        - MCP Tools (File/System)
        """)
    
    def render_chat_interface(self):
        """Render the main chat interface."""
        st.title("🤖 MCP Chat App")
        st.markdown("Chat with Gemini Flash 2.0 using MCP tools for enhanced capabilities!")
        
        # Display chat messages
        for message in st.session_state.messages:
            self.display_message(message)
        
        # Chat input
        if prompt := st.chat_input("Type your message here..."):
            # Add user message
            self.add_message("user", prompt)
            
            # Display user message
            self.display_message({
                "role": "user",
                "content": prompt,
                "timestamp": datetime.now()
            })
            
            # Get AI response
            with st.spinner("🤔 Thinking..."):
                response = self.send_message(prompt)
                
                # Add assistant message
                self.add_message("assistant", response["response"], response.get("tools_used", []))
                
                # Display assistant message
                self.display_message({
                    "role": "assistant",
                    "content": response["response"],
                    "timestamp": response["timestamp"],
                    "tools_used": response.get("tools_used", [])
                })
    
    def render_welcome_screen(self):
        """Render welcome screen for new users."""
        st.title("🤖 Welcome to MCP Chat App!")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        
        with col2:
            st.markdown("""
            ## What is MCP Chat App?
            
            This is an intelligent chat application that combines:
            
            - **🤖 Gemini Flash 2.0**: Google's latest AI model
            - **🔧 MCP Tools**: Model Context Protocol for file and system access
            - **💬 Real-time Chat**: Interactive conversation interface
            - **🛡️ Security**: Safe, controlled access to system resources
            
            ## Getting Started
            
            1. **Check Backend**: Ensure the FastAPI backend is running
            2. **Start Chatting**: Type your message in the chat input
            3. **Use MCP Tools**: Ask about files, directories, or system info
            4. **Explore**: Try different types of questions!
            
            ## Example Questions
            
            - "What files are in the current directory?"
            - "Read the README.md file and summarize it"
            - "What's the current system information?"
            - "Tell me about the project structure"
            """)
            
            if st.button("🚀 Start Chatting!", type="primary"):
                st.session_state.messages = []
                st.session_state.chat_history = []
                st.rerun()
    
    def run(self):
        """Main application runner."""
        # Check backend health
        self.check_backend_health()
        
        # Render sidebar
        self.render_sidebar()
        
        # Main content area
        if not st.session_state.messages:
            self.render_welcome_screen()
        else:
            self.render_chat_interface()

def main():
    """Main function to run the Streamlit app."""
    app = ChatApp()
    app.run()

if __name__ == "__main__":
    main()
