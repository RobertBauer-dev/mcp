"""
System Tools for MCP

This module provides tools for system operations that AI models can use.
It demonstrates how to create safe, controlled access to system commands.
"""

import asyncio
import subprocess
import platform
import logging
import os
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class SystemTools:
    """
    System operation tools for MCP server.
    
    This class provides safe system operations that AI models can use:
    - Executing commands
    - Getting system information
    - Process management
    - Environment information
    """
    
    def __init__(self, allowed_commands: Optional[List[str]] = None):
        """
        Initialize SystemTools with safety restrictions.
        
        Args:
            allowed_commands: List of allowed command patterns (for security)
        """
        self.allowed_commands = allowed_commands or [
            "ls", "pwd", "whoami", "date", "echo", "cat", "head", "tail",
            "grep", "find", "ps", "top", "df", "du", "free", "uptime"
        ]
        logger.info(f"SystemTools initialized with {len(self.allowed_commands)} allowed commands")
    
    def _validate_command(self, command: str) -> bool:
        """
        Validate if a command is allowed for security.
        
        Args:
            command: Command to validate
            
        Returns:
            True if command is allowed, False otherwise
        """
        # Split command into parts
        parts = command.strip().split()
        if not parts:
            return False
        
        # Check if the base command is allowed
        base_command = parts[0].lower()
        
        # Check against allowed commands
        for allowed in self.allowed_commands:
            if base_command == allowed.lower():
                return True
        
        logger.warning(f"Command not allowed: {command}")
        return False
    
    async def execute_command(self, command: str, timeout: int = 30) -> Dict[str, Any]:
        """
        Execute a system command safely.
        
        Args:
            command: Command to execute
            timeout: Timeout in seconds (default: 30)
            
        Returns:
            Dictionary with command results
        """
        try:
            # Validate command
            if not self._validate_command(command):
                return {
                    "success": False,
                    "error": f"Command not allowed: {command}",
                    "stdout": None,
                    "stderr": None,
                    "return_code": None
                }
            
            logger.info(f"Executing command: {command}")
            
            # Execute command asynchronously
            process = await asyncio.create_subprocess_shell(
                command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return {
                    "success": False,
                    "error": f"Command timed out after {timeout} seconds",
                    "stdout": None,
                    "stderr": None,
                    "return_code": None
                }
            
            # Decode output
            stdout_text = stdout.decode('utf-8', errors='replace') if stdout else ""
            stderr_text = stderr.decode('utf-8', errors='replace') if stderr else ""
            
            success = process.returncode == 0
            
            logger.info(f"Command completed with return code: {process.returncode}")
            
            return {
                "success": success,
                "command": command,
                "stdout": stdout_text,
                "stderr": stderr_text,
                "return_code": process.returncode,
                "execution_time": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error executing command {command}: {e}")
            return {
                "success": False,
                "error": str(e),
                "stdout": None,
                "stderr": None,
                "return_code": None
            }
    
    async def get_system_info(self) -> Dict[str, Any]:
        """
        Get comprehensive system information.
        
        Returns:
            Dictionary with system information
        """
        try:
            info = {
                "platform": platform.platform(),
                "system": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "machine": platform.machine(),
                "processor": platform.processor(),
                "python_version": platform.python_version(),
                "python_implementation": platform.python_implementation(),
                "current_working_directory": os.getcwd(),
                "user": os.getenv('USER', 'unknown'),
                "home": os.getenv('HOME', 'unknown'),
                "timestamp": datetime.now().isoformat()
            }
            
            # Get additional info based on platform
            if platform.system() == "Darwin":  # macOS
                info["os_type"] = "macOS"
            elif platform.system() == "Linux":
                info["os_type"] = "Linux"
            elif platform.system() == "Windows":
                info["os_type"] = "Windows"
            else:
                info["os_type"] = "Unknown"
            
            logger.info("Successfully retrieved system information")
            
            return {
                "success": True,
                "system_info": info
            }
            
        except Exception as e:
            logger.error(f"Error getting system info: {e}")
            return {
                "success": False,
                "error": str(e),
                "system_info": None
            }
    
    async def get_process_info(self) -> Dict[str, Any]:
        """
        Get information about running processes.
        
        Returns:
            Dictionary with process information
        """
        try:
            # Use ps command to get process info
            result = await self.execute_command("ps aux")
            
            if result["success"]:
                # Parse ps output (simplified)
                lines = result["stdout"].strip().split('\n')
                processes = []
                
                # Skip header line
                for line in lines[1:]:
                    if line.strip():
                        parts = line.split(None, 10)  # Split on whitespace, max 11 parts
                        if len(parts) >= 11:
                            processes.append({
                                "user": parts[0],
                                "pid": parts[1],
                                "cpu": parts[2],
                                "mem": parts[3],
                                "vsz": parts[4],
                                "rss": parts[5],
                                "tty": parts[6],
                                "stat": parts[7],
                                "start": parts[8],
                                "time": parts[9],
                                "command": parts[10] if len(parts) > 10 else ""
                            })
                
                return {
                    "success": True,
                    "processes": processes,
                    "total_processes": len(processes)
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting process info: {e}")
            return {
                "success": False,
                "error": str(e),
                "processes": None
            }
    
    async def get_disk_usage(self, path: str = ".") -> Dict[str, Any]:
        """
        Get disk usage information for a path.
        
        Args:
            path: Path to check disk usage for (default: current directory)
            
        Returns:
            Dictionary with disk usage information
        """
        try:
            # Use df command to get disk usage
            result = await self.execute_command(f"df -h {path}")
            
            if result["success"]:
                # Parse df output
                lines = result["stdout"].strip().split('\n')
                if len(lines) >= 2:
                    header = lines[0]
                    data = lines[1].split()
                    
                    if len(data) >= 6:
                        usage_info = {
                            "filesystem": data[0],
                            "size": data[1],
                            "used": data[2],
                            "available": data[3],
                            "use_percent": data[4],
                            "mounted_on": data[5],
                            "path": path
                        }
                        
                        return {
                            "success": True,
                            "disk_usage": usage_info
                        }
                
                return {
                    "success": False,
                    "error": "Could not parse disk usage information",
                    "disk_usage": None
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting disk usage for {path}: {e}")
            return {
                "success": False,
                "error": str(e),
                "disk_usage": None
            }
    
    async def get_memory_info(self) -> Dict[str, Any]:
        """
        Get memory usage information.
        
        Returns:
            Dictionary with memory information
        """
        try:
            system = platform.system()
            
            if system == "Darwin":  # macOS
                result = await self.execute_command("vm_stat")
            elif system == "Linux":
                result = await self.execute_command("free -h")
            else:
                return {
                    "success": False,
                    "error": f"Memory info not supported on {system}",
                    "memory_info": None
                }
            
            if result["success"]:
                return {
                    "success": True,
                    "memory_info": {
                        "raw_output": result["stdout"],
                        "system": system,
                        "timestamp": datetime.now().isoformat()
                    }
                }
            else:
                return result
                
        except Exception as e:
            logger.error(f"Error getting memory info: {e}")
            return {
                "success": False,
                "error": str(e),
                "memory_info": None
            }

# Create a global instance for easy access
system_tools = SystemTools()
