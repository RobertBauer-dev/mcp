# 🤖 MCP Chat App

A modern, intelligent chat application that combines **Streamlit**, **FastAPI**, **Gemini Flash 2.0**, and **MCP (Model Context Protocol)** tools for enhanced AI capabilities.

## ✨ Features

- **🤖 Gemini Flash 2.0 Integration**: Powered by Google's latest AI model
- **🔧 MCP Tools**: Safe access to file system and system operations
- **💬 Real-time Chat**: Interactive conversation interface
- **🎨 Beautiful UI**: Modern Streamlit interface with custom styling
- **🛡️ Security**: Controlled access to system resources
- **📱 Responsive**: Works on desktop and mobile devices
- **📊 Chat History**: Persistent conversation memory
- **📤 Export**: Download chat conversations as JSON

## 🏗️ Architecture

```
┌─────────────────┐    HTTP/WebSocket    ┌─────────────────┐
│   Streamlit     │ ◄──────────────────► │   FastAPI       │
│   Frontend      │                      │   Backend       │
│                 │                      │                 │
│ • Chat UI       │                      │ • Gemini AI     │
│ • User Input    │                      │ • MCP Tools     │
│ • Chat Display  │                      │ • API Endpoints │
└─────────────────┘                      └─────────────────┘
                                                    │
                                                    ▼
                                            ┌─────────────────┐
                                            │   MCP Tools     │
                                            │                 │
                                            │ • File Access   │
                                            │ • System Info   │
                                            │ • Commands      │
                                            └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Google Gemini API key
- Git

### 1. Clone and Setup

```bash
# Navigate to the chat app directory
cd chat_app

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp env_template.txt .env

# Edit .env file with your API key
# GOOGLE_API_KEY=your_actual_api_key_here
```

### 2. Get Gemini API Key

1. Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Add it to your `.env` file

### 3. Run the Application

#### Option A: Using Launch Scripts (Recommended)

```bash
# Terminal 1: Start Backend
python run_backend.py

# Terminal 2: Start Frontend
python run_frontend.py
```

#### Option B: Manual Commands

```bash
# Terminal 1: Start Backend
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Start Frontend
cd frontend
streamlit run app.py --server.port 8501
```

### 4. Access the Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🛠️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_API_KEY` | Required | Your Gemini API key |
| `BACKEND_URL` | `http://localhost:8000` | Backend server URL |
| `HOST` | `0.0.0.0` | Backend host address |
| `PORT` | `8000` | Backend port |
| `STREAMLIT_HOST` | `localhost` | Frontend host address |
| `STREAMLIT_PORT` | `8501` | Frontend port |
| `RELOAD` | `true` | Enable auto-reload for backend |

### MCP Tools Configuration

The application includes several MCP tools:

- **`read_file`**: Safely read files from allowed directories
- **`list_directory`**: List directory contents
- **`get_system_info`**: Get system information
- **`execute_command`**: Execute safe system commands

## 💬 Usage Examples

### Basic Chat
```
User: "Hello! How are you today?"
AI: "Hello! I'm doing well, thank you for asking. I'm here to help you with any questions or tasks you might have. How can I assist you today?"
```

### Using MCP Tools
```
User: "What files are in the current directory?"
AI: "Let me check the current directory for you...

[Tool Result: Directory contains 8 items]

The current directory contains 8 items including files and subdirectories. This includes configuration files, source code, and documentation for the project."
```

### File Operations
```
User: "Can you read the README.md file and summarize it?"
AI: "I'll read the README.md file for you...

[Tool Result: Successfully read README.md - 1740 characters]

Based on the README.md file, this is an MCP Learning Project that demonstrates Model Context Protocol concepts..."
```

## 🔧 Development

### Project Structure

```
chat_app/
├── backend/                 # FastAPI backend
│   └── main.py             # Main backend application
├── frontend/                # Streamlit frontend
│   └── app.py              # Main frontend application
├── requirements.txt         # Python dependencies
├── run_backend.py          # Backend launcher script
├── run_frontend.py         # Frontend launcher script
├── env_template.txt        # Environment variables template
└── README.md               # This file
```

### Adding New MCP Tools

1. **Define the tool function** in `backend/main.py`:

```python
async def _new_tool(self, parameter: str) -> Dict[str, Any]:
    """Description of what the tool does."""
    try:
        # Tool implementation
        result = "tool result"
        return {"success": True, "result": result}
    except Exception as e:
        return {"success": False, "error": str(e)}
```

2. **Register the tool** in the `MCPToolManager`:

```python
self.tools["new_tool"] = {
    "description": "Description of the new tool",
    "parameters": {"parameter": "string"},
    "function": self._new_tool
}
```

3. **Update the response generation** to use the new tool when appropriate.

### Customizing the UI

The Streamlit frontend uses custom CSS for styling. Modify the CSS in `frontend/app.py` to change:

- Colors and themes
- Message layouts
- Button styles
- Overall appearance

## 🧪 Testing

### Backend Testing

```bash
# Test backend health
curl http://localhost:8000/health

# Test available tools
curl http://localhost:8000/tools

# Test chat endpoint
curl -X POST http://localhost:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello!", "use_mcp_tools": true}'
```

### Frontend Testing

1. Open the Streamlit app in your browser
2. Test the chat interface
3. Verify MCP tools are working
4. Check responsive design on different screen sizes

## 🚨 Security Considerations

- **File Access**: MCP tools only access files within allowed directories
- **Command Execution**: Only safe, whitelisted commands are allowed
- **Path Validation**: Prevents directory traversal attacks
- **Input Sanitization**: All user inputs are validated

## 🐛 Troubleshooting

### Common Issues

1. **Backend Connection Failed**
   - Check if backend is running on port 8000
   - Verify firewall settings
   - Check backend logs for errors

2. **Gemini API Errors**
   - Verify your API key is correct
   - Check API quota and limits
   - Ensure internet connectivity

3. **MCP Tools Not Working**
   - Check backend logs for tool execution errors
   - Verify file permissions
   - Check if tools are properly registered

### Debug Mode

Enable debug logging by setting environment variables:

```bash
export LOG_LEVEL=DEBUG
export RELOAD=true
```

## 📚 API Documentation

Once the backend is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Key Endpoints

- `GET /` - Root endpoint with app info
- `GET /health` - Health check
- `GET /tools` - Available MCP tools
- `POST /chat` - Main chat endpoint
- `WS /ws/chat` - WebSocket chat endpoint

## 🔮 Future Enhancements

- [ ] Database integration for persistent chat storage
- [ ] User authentication and authorization
- [ ] More MCP tools (database, API integrations)
- [ ] Real-time collaboration features
- [ ] Mobile app version
- [ ] Advanced analytics and insights
- [ ] Plugin system for custom tools

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🙏 Acknowledgments

- **Google Gemini**: For providing the AI capabilities
- **Streamlit**: For the beautiful frontend framework
- **FastAPI**: For the high-performance backend
- **MCP Community**: For the Model Context Protocol specification

---

**Happy Chatting! 🤖✨**
