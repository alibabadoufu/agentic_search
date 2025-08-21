"""ReAct agent for file search using LangGraph with proper tool binding."""

import asyncio
from typing import List, Optional, Any, Dict

from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_core.messages import HumanMessage, SystemMessage
from loguru import logger

from .config import Config
from .tools import SearchTools


class AgenticSearchAgent:
    """ReAct agent that uses tools to search through files with proper tool binding."""

    def __init__(self, config: Config):
        """Initialize the ReAct agent.

        Args:
            config: Configuration settings
        """
        self.config = config
        self.search_paths = ["."]
        self.tools_instance = SearchTools(self.search_paths)

        # Initialize LLM
        self.llm = self._initialize_llm()

        # Create tools
        self.tools = self._create_tools()

        # Bind tools to LLM
        self.llm_with_tools = self.llm.bind_tools(self.tools)

        # Create ReAct agent
        self.agent = self._create_agent()

    def _initialize_llm(self):
        """Initialize the language model based on configuration."""
        if self.config.openai_api_key:
            return ChatOpenAI(
                model="gpt-4-turbo-preview",
                api_key=self.config.openai_api_key,
                temperature=0.1
            )
        elif self.config.anthropic_api_key:
            return ChatAnthropic(
                model="claude-3-sonnet-20240229",
                api_key=self.config.anthropic_api_key,
                temperature=0.1
            )
        else:
            raise ValueError("No API key configured for LLM")

    def _create_tools(self):
        """Create LangChain tools for the agent."""
        @tool
        def grep_search(pattern: str, case_insensitive: bool = True) -> str:
            """Search for a pattern in files using grep-like functionality.

            Args:
                pattern: Regex pattern to search for
                case_insensitive: Whether search should be case insensitive

            Returns:
                JSON string with search results
            """
            results = self.tools_instance.grep_search(pattern, case_insensitive)
            return self._format_search_results(results)

        @tool
        def read_file_content(
            file_path: str,
            start_line: Optional[int] = None,
            end_line: Optional[int] = None,
            max_lines: int = 50
        ) -> str:
            """Read content from a specific file.

            Args:
                file_path: Path to the file
                start_line: Starting line number (1-indexed)
                end_line: Ending line number (1-indexed)
                max_lines: Maximum number of lines to read

            Returns:
                JSON string with file content
            """
            result = self.tools_instance.read_file_content(file_path, start_line, end_line, max_lines)
            return self._format_tool_result(result)

        @tool
        def list_directory(dir_path: str = ".") -> str:
            """List contents of a directory.

            Args:
                dir_path: Path to the directory

            Returns:
                JSON string with directory contents
            """
            result = self.tools_instance.list_directory(dir_path)
            return self._format_tool_result(result)

        @tool
        def next_page() -> str:
            """Read the next page of the currently open file.

            Returns:
                JSON string with next page content
            """
            result = self.tools_instance.next_page()
            return self._format_tool_result(result)

        @tool
        def previous_page() -> str:
            """Read the previous page of the currently open file.

            Returns:
                JSON string with previous page content
            """
            result = self.tools_instance.previous_page()
            return self._format_tool_result(result)

        @tool
        def open_file(file_path: str) -> str:
            """Open a file for reading.

            Args:
                file_path: Path to the file

            Returns:
                JSON string with initial file content
            """
            result = self.tools_instance.open_file(file_path)
            return self._format_tool_result(result)

        @tool
        def get_file_info(file_path: str) -> str:
            """Get information about a file.

            Args:
                file_path: Path to the file

            Returns:
                JSON string with file information
            """
            result = self.tools_instance.get_file_info(file_path)
            return self._format_tool_result(result)

        return [
            grep_search,
            read_file_content,
            list_directory,
            next_page,
            previous_page,
            open_file,
            get_file_info
        ]

    def _create_agent(self):
        """Create the ReAct agent using LangGraph's create_react_agent."""
        system_prompt = """You are a ReAct agent that searches through files to answer questions about code and documentation.

You have access to several tools to help you find information:
- **grep_search**: Search for patterns in files using regex
- **read_file_content**: Read content from a specific file
- **list_directory**: List contents of a directory
- **next_page/previous_page**: Navigate through long files
- **open_file**: Open a file for reading
- **get_file_info**: Get information about a file

Think step-by-step about what you need to find, then use the appropriate tools. Be thorough but efficient in your search.

When you have enough information to answer the question, provide a clear and comprehensive answer."""

        return create_react_agent(
            model=self.llm,
            tools=self.tools,
            state_modifier=SystemMessage(content=system_prompt)
        )

    def _format_search_results(self, results) -> str:
        """Format search results as a JSON string."""
        formatted_results = []
        for result in results[:10]:  # Limit to first 10 results
            formatted_results.append({
                "file_path": result.file_path,
                "line_number": result.line_number,
                "line_content": result.line_content,
                "match_text": result.match_text,
                "context_before": result.context_before,
                "context_after": result.context_after
            })

        return f"Found {len(results)} matches:\n{formatted_results}"

    def _format_tool_result(self, result) -> str:
        """Format tool result as a JSON string."""
        if isinstance(result, dict):
            return str(result)
        return str(result)

    async def search(self, query: str, search_paths: Optional[List[str]] = None) -> str:
        """Main search method using ReAct agent.

        Args:
            query: User's search query
            search_paths: Optional list of paths to search in

        Returns:
            Final answer from the agent
        """
        logger.info(f"Starting ReAct agent search for: {query}")

        # Update search paths if provided
        if search_paths:
            self.search_paths = search_paths
            self.tools_instance = SearchTools(self.search_paths)

        try:
            # Create initial message
            initial_message = HumanMessage(content=f"I need to search for information about: {query}")

            # Run the agent
            result = await self.agent.ainvoke(
                {"messages": [initial_message]},
                {"recursion_limit": self.config.max_search_iterations}
            )

            # Extract the final answer from the messages
            messages = result.get("messages", [])
            if messages:
                # Get the last AI message
                for message in reversed(messages):
                    if hasattr(message, 'type') and message.type == "ai":
                        return message.content

                # If no AI message found, return the last message content
                return str(messages[-1].content)

            return "No response generated by the agent."

        except Exception as e:
            logger.error(f"Error during ReAct search: {e}")
            return f"An error occurred during the search: {e}"
