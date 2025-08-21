"""
File Tools for MCP

This module provides tools for file system operations that AI models can use.
It demonstrates how to create safe, controlled access to file operations.
"""

import os
import json
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class FileTools:
    """
    File system tools for MCP server.
    
    This class provides safe file operations that AI models can use:
    - Reading files
    - Writing files
    - Listing directories
    - Getting file information
    """
    
    def __init__(self, base_path: str = "."):
        """
        Initialize FileTools with a base path for safety.
        
        Args:
            base_path: Base directory for file operations (default: current directory)
        """
        self.base_path = Path(base_path).resolve()
        logger.info(f"FileTools initialized with base path: {self.base_path}")
    
    def _validate_path(self, file_path: str) -> Path:
        """
        Validate and sanitize file paths for security.
        
        Args:
            file_path: Path to validate
            
        Returns:
            Resolved Path object
            
        Raises:
            ValueError: If path is outside allowed base directory
        """
        # Convert to Path object
        path = Path(file_path)
        
        # Resolve to absolute path
        if not path.is_absolute():
            path = (self.base_path / path).resolve()
        else:
            path = path.resolve()
        
        # Security check: ensure path is within base directory
        try:
            path.relative_to(self.base_path)
        except ValueError:
            raise ValueError(f"Path {file_path} is outside allowed directory {self.base_path}")
        
        return path
    
    async def read_file(self, file_path: str, encoding: str = "utf-8") -> Dict[str, Any]:
        """
        Read a file and return its contents.
        
        Args:
            file_path: Path to the file to read
            encoding: File encoding (default: utf-8)
            
        Returns:
            Dictionary with file contents and metadata
        """
        try:
            path = self._validate_path(file_path)
            
            if not path.exists():
                return {
                    "success": False,
                    "error": f"File not found: {file_path}",
                    "content": None,
                    "metadata": None
                }
            
            # Read file content
            with open(path, 'r', encoding=encoding) as f:
                content = f.read()
            
            # Get file metadata
            stat = path.stat()
            metadata = {
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "is_file": path.is_file(),
                "is_directory": path.is_dir()
            }
            
            logger.info(f"Successfully read file: {file_path}")
            
            return {
                "success": True,
                "content": content,
                "metadata": metadata,
                "file_path": str(path)
            }
            
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {
                "success": False,
                "error": str(e),
                "content": None,
                "metadata": None
            }
    
    async def write_file(self, file_path: str, content: str, encoding: str = "utf-8") -> Dict[str, Any]:
        """
        Write content to a file.
        
        Args:
            file_path: Path to the file to write
            content: Content to write to the file
            encoding: File encoding (default: utf-8)
            
        Returns:
            Dictionary with operation result
        """
        try:
            path = self._validate_path(file_path)
            
            # Create parent directories if they don't exist
            path.parent.mkdir(parents=True, exist_ok=True)
            
            # Write content to file
            with open(path, 'w', encoding=encoding) as f:
                f.write(content)
            
            # Get updated metadata
            stat = path.stat()
            metadata = {
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "is_file": path.is_file(),
                "is_directory": path.is_dir()
            }
            
            logger.info(f"Successfully wrote file: {file_path}")
            
            return {
                "success": True,
                "message": f"File written successfully: {file_path}",
                "metadata": metadata,
                "file_path": str(path)
            }
            
        except Exception as e:
            logger.error(f"Error writing file {file_path}: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def list_directory(self, dir_path: str = ".") -> Dict[str, Any]:
        """
        List contents of a directory.
        
        Args:
            dir_path: Path to the directory to list (default: current directory)
            
        Returns:
            Dictionary with directory contents
        """
        try:
            path = self._validate_path(dir_path)
            
            if not path.exists():
                return {
                    "success": False,
                    "error": f"Directory not found: {dir_path}",
                    "contents": None
                }
            
            if not path.is_dir():
                return {
                    "success": False,
                    "error": f"Path is not a directory: {dir_path}",
                    "contents": None
                }
            
            # List directory contents
            contents = []
            for item in path.iterdir():
                stat = item.stat()
                contents.append({
                    "name": item.name,
                    "path": str(item.relative_to(self.base_path)),
                    "is_file": item.is_file(),
                    "is_directory": item.is_dir(),
                    "size": stat.st_size if item.is_file() else None,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat()
                })
            
            # Sort: directories first, then files, both alphabetically
            contents.sort(key=lambda x: (not x["is_directory"], x["name"].lower()))
            
            logger.info(f"Successfully listed directory: {dir_path}")
            
            return {
                "success": True,
                "contents": contents,
                "directory": str(path.relative_to(self.base_path)),
                "total_items": len(contents)
            }
            
        except Exception as e:
            logger.error(f"Error listing directory {dir_path}: {e}")
            return {
                "success": False,
                "error": str(e),
                "contents": None
            }
    
    async def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """
        Get detailed information about a file or directory.
        
        Args:
            file_path: Path to the file or directory
            
        Returns:
            Dictionary with file information
        """
        try:
            path = self._validate_path(file_path)
            
            if not path.exists():
                return {
                    "success": False,
                    "error": f"File not found: {file_path}",
                    "info": None
                }
            
            stat = path.stat()
            info = {
                "name": path.name,
                "path": str(path.relative_to(self.base_path)),
                "absolute_path": str(path),
                "is_file": path.is_file(),
                "is_directory": path.is_dir(),
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "permissions": oct(stat.st_mode)[-3:],  # Unix permissions
                "owner": stat.st_uid,
                "group": stat.st_gid
            }
            
            # Add file extension if it's a file
            if path.is_file():
                info["extension"] = path.suffix
                info["stem"] = path.stem
            
            logger.info(f"Successfully got file info: {file_path}")
            
            return {
                "success": True,
                "info": info
            }
            
        except Exception as e:
            logger.error(f"Error getting file info for {file_path}: {e}")
            return {
                "success": False,
                "error": str(e),
                "info": None
            }

# Create a global instance for easy access
file_tools = FileTools()
