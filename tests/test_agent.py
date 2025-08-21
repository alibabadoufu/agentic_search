"""Tests for the Agentic Search Agent."""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock

from src.agentic_search.agent import AgenticSearchAgent, AgentState
from src.agentic_search.config import Config


@pytest.fixture
def mock_config():
    """Create a mock configuration for testing."""
    return Config(
        openai_api_key="test-key",
        context7_api_key="test-context7-key",
        max_search_iterations=2,
        max_context_length=1000
    )


@pytest.fixture
def mock_agent(mock_config):
    """Create a mock agent for testing."""
    with patch('src.agentic_search.agent.ChatOpenAI'):
        agent = AgenticSearchAgent(mock_config)
        return agent


def test_agent_initialization(mock_config):
    """Test agent initialization."""
    with patch('src.agentic_search.agent.ChatOpenAI'):
        agent = AgenticSearchAgent(mock_config)
        assert agent.config == mock_config
        assert agent.search_engine is not None
        assert agent.context7_integration is not None


def test_agent_state_creation():
    """Test AgentState creation."""
    state = AgentState(
        query="test query",
        search_paths=["./test"]
    )
    assert state.query == "test query"
    assert state.search_paths == ["./test"]
    assert state.current_iteration == 0
    assert not state.found_answer


@pytest.mark.asyncio
async def test_analyze_query(mock_agent):
    """Test query analysis functionality."""
    mock_agent.llm.ainvoke = AsyncMock(return_value=Mock(content='{"refined_query": "improved query"}'))

    state = AgentState(query="original query")

    result = await mock_agent._analyze_query(state)

    assert "refined_query" in result
    mock_agent.llm.ainvoke.assert_called_once()


@pytest.mark.asyncio
async def test_search_files(mock_agent):
    """Test file search functionality."""
    with patch.object(mock_agent.search_engine, 'search_files') as mock_search:
        mock_search.return_value = [{"file_name": "test.py", "matches": []}]

        state = AgentState(query="test query", search_paths=["./"])

        result = await mock_agent._search_files(state)

        assert "search_results" in result
        mock_search.assert_called_once()


@pytest.mark.asyncio
async def test_evaluate_results(mock_agent):
    """Test result evaluation."""
    state = AgentState(
        query="test query",
        search_results=[{"file_name": "test.py", "matches": [{"context": "test"}]}],
        context7_results=[],
        current_iteration=1
    )

    result = await mock_agent._evaluate_results(state)

    assert "confidence_score" in result
    assert "found_answer" in result
    assert "current_iteration" in result


def test_should_continue_search(mock_agent):
    """Test search continuation logic."""
    # Test with found answer
    state = AgentState(found_answer=True)
    assert mock_agent._should_continue_search(state) == "generate_answer"

    # Test with max iterations reached
    state = AgentState(
        found_answer=False,
        current_iteration=5,
        max_iterations=5
    )
    assert mock_agent._should_continue_search(state) == "generate_answer"

    # Test continue searching
    state = AgentState(
        found_answer=False,
        current_iteration=2,
        max_iterations=5
    )
    assert mock_agent._should_continue_search(state) == "continue"


def test_parse_json_response(mock_agent):
    """Test JSON response parsing."""
    # Valid JSON
    content = 'Here is the result: {"key": "value"}'
    result = mock_agent._parse_json_response(content)
    assert result == {"key": "value"}

    # Invalid JSON
    content = 'No JSON here'
    result = mock_agent._parse_json_response(content)
    assert result == {}


def test_format_results_summary(mock_agent):
    """Test results summary formatting."""
    state = AgentState(
        search_results=[
            {"file_name": "test1.py", "total_matches": 5},
            {"file_name": "test2.py", "total_matches": 3}
        ],
        context7_results=[
            {"library_name": "langchain"},
            {"library_name": "fastapi"}
        ]
    )

    summary = mock_agent._format_results_summary(state)

    assert "File Search Results" in summary
    assert "Context7 Results" in summary
    assert "test1.py: 5 matches" in summary
    assert "langchain" in summary
