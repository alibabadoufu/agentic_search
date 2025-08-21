"""Tools for the ReAct agent to search and navigate files."""

import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass

from loguru import logger


@dataclass
class FilePosition:
    """Represents a position in a file."""
    file_path: str
    line_number: int
    column: int = 0


@dataclass
class SearchResult:
    """Result of a search operation."""
    file_path: str
    line_number: int
    line_content: str
    match_text: str
    context_before: List[str]
    context_after: List[str]


class SearchTools:
    """Collection of tools for file search and navigation."""

    def __init__(self, search_paths: List[str], context_lines: int = 3):
        """Initialize search tools.

        Args:
            search_paths: List of paths to search in
            context_lines: Number of context lines to include around matches
        """
        self.search_paths = [Path(p).resolve() for p in search_paths]
        self.context_lines = context_lines
        self.current_file: Optional[Path] = None
        self.current_line: int = 1
        self.file_cache: Dict[str, List[str]] = {}

    def grep_search(self, pattern: str, case_insensitive: bool = True) -> List[SearchResult]:
        """Search for a pattern in files using grep-like functionality.

        Args:
            pattern: Regex pattern to search for
            case_insensitive: Whether search should be case insensitive

        Returns:
            List of search results
        """
        results = []
        flags = re.IGNORECASE if case_insensitive else 0

        try:
            compiled_pattern = re.compile(pattern, flags)
        except re.error as e:
            logger.error(f"Invalid regex pattern '{pattern}': {e}")
            return results

        for search_path in self.search_paths:
            if not search_path.exists():
                continue

            for file_path in self._walk_files(search_path):
                if not self._is_text_file(file_path):
                    continue

                try:
                    lines = self._read_file_lines(file_path)
                    if str(file_path) not in self.file_cache:
                        self.file_cache[str(file_path)] = lines

                    for line_num, line in enumerate(lines, 1):
                        match = compiled_pattern.search(line)
                        if match:
                            # Get context lines
                            start_line = max(0, line_num - self.context_lines - 1)
                            end_line = min(len(lines), line_num + self.context_lines)

                            context_before = lines[start_line:line_num-1]
                            context_after = lines[line_num:end_line]

                            results.append(SearchResult(
                                file_path=str(file_path),
                                line_number=line_num,
                                line_content=line.rstrip('\n'),
                                match_text=match.group(),
                                context_before=context_before,
                                context_after=context_after
                            ))

                except Exception as e:
                    logger.error(f"Error searching file {file_path}: {e}")

        return results

    def read_file_content(
        self,
        file_path: str,
        start_line: Optional[int] = None,
        end_line: Optional[int] = None,
        max_lines: int = 50
    ) -> Dict[str, Any]:
        """Read content from a specific file.

        Args:
            file_path: Path to the file
            start_line: Starting line number (1-indexed)
            end_line: Ending line number (1-indexed)
            max_lines: Maximum number of lines to read

        Returns:
            Dictionary with file content and metadata
        """
        path = Path(file_path).resolve()

        if not path.exists():
            return {"error": f"File not found: {file_path}"}

        if not path.is_file():
            return {"error": f"Not a file: {file_path}"}

        try:
            lines = self._read_file_lines(path)
            total_lines = len(lines)

            # Determine line range
            if start_line is None:
                start_line = 1
            if end_line is None:
                end_line = min(start_line + max_lines - 1, total_lines)

            start_line = max(1, min(start_line, total_lines))
            end_line = max(start_line, min(end_line, total_lines))

            # Get content
            content_lines = lines[start_line-1:end_line]

            return {
                "file_path": str(path),
                "file_name": path.name,
                "content": '\n'.join(content_lines),
                "start_line": start_line,
                "end_line": end_line,
                "total_lines": total_lines,
                "has_more_before": start_line > 1,
                "has_more_after": end_line < total_lines
            }

        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return {"error": f"Error reading file: {e}"}

    def list_directory(self, dir_path: str) -> Dict[str, Any]:
        """List contents of a directory.

        Args:
            dir_path: Path to the directory

        Returns:
            Dictionary with directory contents
        """
        path = Path(dir_path).resolve()

        if not path.exists():
            return {"error": f"Directory not found: {dir_path}"}

        if not path.is_dir():
            return {"error": f"Not a directory: {dir_path}"}

        try:
            contents = []
            for item in sorted(path.iterdir()):
                contents.append({
                    "name": item.name,
                    "path": str(item),
                    "type": "directory" if item.is_dir() else "file",
                    "size": item.stat().st_size if item.is_file() else None
                })

            return {
                "directory_path": str(path),
                "contents": contents,
                "total_items": len(contents)
            }

        except Exception as e:
            logger.error(f"Error listing directory {dir_path}: {e}")
            return {"error": f"Error listing directory: {e}"}

    def next_page(self) -> Dict[str, Any]:
        """Read the next page of the current file.

        Returns:
            Dictionary with next page content
        """
        if not self.current_file:
            return {"error": "No file is currently open"}

        current_end = getattr(self, 'current_end_line', 0)
        max_lines = 50

        return self.read_file_content(
            str(self.current_file),
            start_line=current_end + 1,
            max_lines=max_lines
        )

    def previous_page(self) -> Dict[str, Any]:
        """Read the previous page of the current file.

        Returns:
            Dictionary with previous page content
        """
        if not self.current_file:
            return {"error": "No file is currently open"}

        current_start = getattr(self, 'current_start_line', 1)
        max_lines = 50

        if current_start <= 1:
            return {"error": "Already at the beginning of the file"}

        new_start = max(1, current_start - max_lines)

        return self.read_file_content(
            str(self.current_file),
            start_line=new_start,
            max_lines=max_lines
        )

    def open_file(self, file_path: str) -> Dict[str, Any]:
        """Open a file for reading.

        Args:
            file_path: Path to the file

        Returns:
            Dictionary with initial file content
        """
        self.current_file = Path(file_path).resolve()

        result = self.read_file_content(str(self.current_file), max_lines=50)

        if "content" in result:
            self.current_start_line = result["start_line"]
            self.current_end_line = result["end_line"]
            result["status"] = f"Opened file: {self.current_file.name}"

        return result

    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get information about a file.

        Args:
            file_path: Path to the file

        Returns:
            Dictionary with file information
        """
        path = Path(file_path).resolve()

        if not path.exists():
            return {"error": f"File not found: {file_path}"}

        try:
            stat = path.stat()
            return {
                "file_path": str(path),
                "file_name": path.name,
                "file_size": stat.st_size,
                "created_time": stat.st_ctime,
                "modified_time": stat.st_mtime,
                "is_text_file": self._is_text_file(path)
            }

        except Exception as e:
            logger.error(f"Error getting file info for {file_path}: {e}")
            return {"error": f"Error getting file info: {e}"}

    def _walk_files(self, path: Path) -> List[Path]:
        """Walk through directory and return all files."""
        files = []
        try:
            if path.is_file():
                files.append(path)
            else:
                for file_path in path.rglob("*"):
                    if file_path.is_file():
                        files.append(file_path)
        except PermissionError:
            logger.warning(f"Permission denied accessing {path}")
        except Exception as e:
            logger.error(f"Error walking path {path}: {e}")

        return files

    def _read_file_lines(self, file_path: Path) -> List[str]:
        """Read file lines, handling encoding issues."""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.readlines()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return []

    def _is_text_file(self, file_path: Path) -> bool:
        """Check if a file is a text file based on extension."""
        text_extensions = {
            '.py', '.js', '.ts', '.tsx', '.jsx', '.java', '.cpp', '.c', '.go', '.rs',
            '.md', '.txt', '.rst', '.adoc', '.json', '.yaml', '.yml', '.xml', '.html',
            '.css', '.scss', '.toml', '.ini', '.cfg', '.conf', '.log', '.sh', '.bash'
        }
        return file_path.suffix.lower() in text_extensions

    def get_available_tools(self) -> List[Dict[str, Any]]:
        """Get list of available tools for the agent.

        Returns:
            List of tool descriptions
        """
        return [
            {
                "name": "grep_search",
                "description": "Search for a pattern in files using regex",
                "parameters": {
                    "pattern": "Regex pattern to search for",
                    "case_insensitive": "Whether search should be case insensitive (default: true)"
                }
            },
            {
                "name": "read_file_content",
                "description": "Read content from a specific file",
                "parameters": {
                    "file_path": "Path to the file",
                    "start_line": "Starting line number (optional)",
                    "end_line": "Ending line number (optional)",
                    "max_lines": "Maximum number of lines to read (default: 50)"
                }
            },
            {
                "name": "list_directory",
                "description": "List contents of a directory",
                "parameters": {
                    "dir_path": "Path to the directory"
                }
            },
            {
                "name": "next_page",
                "description": "Read the next page of the currently open file",
                "parameters": {}
            },
            {
                "name": "previous_page",
                "description": "Read the previous page of the currently open file",
                "parameters": {}
            },
            {
                "name": "open_file",
                "description": "Open a file for reading",
                "parameters": {
                    "file_path": "Path to the file"
                }
            },
            {
                "name": "get_file_info",
                "description": "Get information about a file",
                "parameters": {
                    "file_path": "Path to the file"
                }
            }
        ]
