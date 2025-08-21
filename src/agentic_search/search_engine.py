"""Search engine for file system and content analysis."""

import json
import os
import re
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple, Any
import mimetypes

import PyPDF2
import docx
import openpyxl
from loguru import logger

from .config import Config


class SearchEngine:
    """Intelligent file search and content analysis engine."""

    def __init__(self, config: Config):
        """Initialize search engine.

        Args:
            config: Configuration settings
        """
        self.config = config
        self.supported_extensions = set(config.supported_extensions)

    def search_files(
        self,
        query: str,
        search_paths: List[str],
        case_sensitive: bool = False,
        file_patterns: Optional[List[str]] = None
    ) -> List[Dict[str, Any]]:
        """Search for files containing the query.

        Args:
            query: Search query
            search_paths: List of paths to search in
            case_sensitive: Whether search should be case sensitive
            file_patterns: File patterns to include (optional)

        Returns:
            List of matching files with context
        """
        results = []
        searched_files = set()

        for search_path in search_paths:
            path = Path(search_path)
            if not path.exists():
                logger.warning(f"Search path does not exist: {search_path}")
                continue

            for file_path in self._walk_files(path):
                if file_path in searched_files:
                    continue

                searched_files.add(file_path)

                # Check file pattern filter
                if file_patterns:
                    if not any(file_path.match(pattern) for pattern in file_patterns):
                        continue

                # Check if file type is supported
                if file_path.suffix.lower() not in self.supported_extensions:
                    continue

                try:
                    matches = self._search_file_content(file_path, query, case_sensitive)
                    if matches:
                        results.append({
                            "file_path": str(file_path),
                            "file_name": file_path.name,
                            "file_type": file_path.suffix,
                            "matches": matches,
                            "total_matches": len(matches)
                        })
                except Exception as e:
                    logger.error(f"Error searching file {file_path}: {e}")

        return results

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

    def _search_file_content(
        self,
        file_path: Path,
        query: str,
        case_sensitive: bool = False
    ) -> List[Dict[str, Any]]:
        """Search for query in file content.

        Args:
            file_path: Path to the file
            query: Search query
            case_sensitive: Whether search should be case sensitive

        Returns:
            List of matches with context
        """
        content = self._read_file_content(file_path)
        if not content:
            return []

        # Prepare search flags
        flags = re.MULTILINE
        if not case_sensitive:
            flags |= re.IGNORECASE

        # Create search pattern
        pattern = re.compile(re.escape(query), flags)

        matches = []
        for match in pattern.finditer(content):
            start_pos = max(0, match.start() - self.config.max_context_length // 2)
            end_pos = min(len(content), match.end() + self.config.max_context_length // 2)

            context = content[start_pos:end_pos]

            # Get line number
            line_number = content[:match.start()].count('\n') + 1

            matches.append({
                "match_text": match.group(),
                "context": context,
                "line_number": line_number,
                "start_position": match.start(),
                "end_position": match.end()
            })

        return matches

    def _read_file_content(self, file_path: Path) -> str:
        """Read file content based on file type.

        Args:
            file_path: Path to the file

        Returns:
            File content as string
        """
        try:
            if file_path.suffix.lower() == '.pdf':
                return self._read_pdf(file_path)
            elif file_path.suffix.lower() == '.docx':
                return self._read_docx(file_path)
            elif file_path.suffix.lower() == '.xlsx':
                return self._read_excel(file_path)
            else:
                # Text-based files
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    return f.read()
        except Exception as e:
            logger.error(f"Error reading file {file_path}: {e}")
            return ""

    def _read_pdf(self, file_path: Path) -> str:
        """Read PDF file content."""
        content = []
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    content.append(page.extract_text())
        except Exception as e:
            logger.error(f"Error reading PDF {file_path}: {e}")

        return '\n'.join(content)

    def _read_docx(self, file_path: Path) -> str:
        """Read DOCX file content."""
        try:
            doc = docx.Document(file_path)
            return '\n'.join([paragraph.text for paragraph in doc.paragraphs])
        except Exception as e:
            logger.error(f"Error reading DOCX {file_path}: {e}")
            return ""

    def _read_excel(self, file_path: Path) -> str:
        """Read Excel file content."""
        content = []
        try:
            workbook = openpyxl.load_workbook(file_path)
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                content.append(f"Sheet: {sheet_name}")
                for row in sheet.iter_rows(values_only=True):
                    row_text = ' | '.join([str(cell) if cell is not None else '' for cell in row])
                    content.append(row_text)
        except Exception as e:
            logger.error(f"Error reading Excel {file_path}: {e}")

        return '\n'.join(content)

    def analyze_file_structure(
        self,
        search_paths: List[str]
    ) -> Dict[str, Any]:
        """Analyze the file structure and content types.

        Args:
            search_paths: List of paths to analyze

        Returns:
            Analysis results
        """
        analysis = {
            "total_files": 0,
            "file_types": {},
            "directories": [],
            "supported_files": 0,
            "unsupported_files": 0
        }

        for search_path in search_paths:
            path = Path(search_path)
            if not path.exists():
                continue

            for file_path in self._walk_files(path):
                analysis["total_files"] += 1

                if path.is_dir():
                    dir_str = str(path)
                    if dir_str not in analysis["directories"]:
                        analysis["directories"].append(dir_str)

                file_type = file_path.suffix.lower()
                analysis["file_types"][file_type] = analysis["file_types"].get(file_type, 0) + 1

                if file_type in self.supported_extensions:
                    analysis["supported_files"] += 1
                else:
                    analysis["unsupported_files"] += 1

        return analysis

    def get_file_metadata(self, file_path: str) -> Optional[Dict[str, Any]]:
        """Get metadata for a specific file.

        Args:
            file_path: Path to the file

        Returns:
            File metadata
        """
        path = Path(file_path)
        if not path.exists():
            return None

        try:
            stat = path.stat()
            return {
                "file_path": str(path),
                "file_name": path.name,
                "file_size": stat.st_size,
                "file_type": path.suffix,
                "created_time": stat.st_ctime,
                "modified_time": stat.st_mtime,
                "is_supported": path.suffix.lower() in self.supported_extensions,
                "mime_type": mimetypes.guess_type(str(path))[0]
            }
        except Exception as e:
            logger.error(f"Error getting metadata for {file_path}: {e}")
            return None
