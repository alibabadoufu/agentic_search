"""Configuration management for Agentic Search."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv


@dataclass
class Config:
    """Configuration settings for the agentic search system."""

    # API Keys
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None

    # Search settings
    max_search_iterations: int = 5
    max_context_length: int = 8000
    search_timeout: int = 30

    # File system settings
    supported_extensions: tuple = (
        ".py", ".js", ".ts", ".tsx", ".jsx", ".md", ".txt",
        ".json", ".yaml", ".yml", ".xml", ".html", ".css",
        ".pdf", ".docx", ".xlsx", ".csv", ".log"
    )

    # File system settings
    max_file_size: int = 10 * 1024 * 1024  # 10MB max file size

    # Logging settings
    log_level: str = "INFO"
    log_file: Optional[str] = None

    @classmethod
    def from_env(cls) -> "Config":
        """Load configuration from environment variables."""
        load_dotenv()

        return cls(
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
            max_search_iterations=int(os.getenv("MAX_SEARCH_ITERATIONS", "5")),
            max_context_length=int(os.getenv("MAX_CONTEXT_LENGTH", "8000")),
            search_timeout=int(os.getenv("SEARCH_TIMEOUT", "30")),
            max_file_size=int(os.getenv("MAX_FILE_SIZE", str(10 * 1024 * 1024))),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            log_file=os.getenv("LOG_FILE"),
        )

    def validate(self) -> None:
        """Validate configuration settings."""
        if not self.openai_api_key and not self.anthropic_api_key:
            raise ValueError(
                "At least one API key (OPENAI_API_KEY or ANTHROPIC_API_KEY) must be provided"
            )

        if self.max_search_iterations <= 0:
            raise ValueError("MAX_SEARCH_ITERATIONS must be greater than 0")

        if self.max_context_length <= 0:
            raise ValueError("MAX_CONTEXT_LENGTH must be greater than 0")

        if self.search_timeout <= 0:
            raise ValueError("SEARCH_TIMEOUT must be greater than 0")
