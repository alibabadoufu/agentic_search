# Agentic Search Implementation Guide

## Architecture Overview

The Agentic Search system is built around several core components that work together to provide intelligent, iterative search capabilities.

### Core Components

#### 1. AgenticSearchAgent (`agent.py`)

The main orchestrator that uses LangGraph to manage the search workflow. The agent follows this state machine:

```mermaid
graph TD
    A[Analyze Query] --> B[Search Files]
    A --> C[Search Context7]
    B --> D[Evaluate Results]
    C --> D
    D --> E{Continue Search?}
    E -->|Yes| F[Refine Search]
    E -->|No| G[Generate Answer]
    F --> B
    F --> C
    G --> H[End]
```

**Key Features:**
- **State Management**: Uses `AgentState` to track search progress
- **Iterative Refinement**: Automatically improves search queries based on results
- **Parallel Processing**: Searches files and documentation simultaneously
- **LLM Integration**: Uses OpenAI or Anthropic models for reasoning

#### 2. SearchEngine (`search_engine.py`)

Handles file system search and content analysis with support for multiple file formats:

**Supported File Types:**
- Code files (`.py`, `.js`, `.ts`, `.java`, etc.)
- Documentation (`.md`, `.txt`, `.rst`)
- Data files (`.json`, `.yaml`, `.xml`, `.csv`)
- Office documents (`.pdf`, `.docx`, `.xlsx`)
- Web files (`.html`, `.css`)
- Configuration files (`.toml`, `.ini`, `.cfg`)
- Log files (`.log`)

**Search Features:**
- Case-sensitive/insensitive search
- Context extraction around matches
- File pattern filtering
- File metadata extraction

#### 3. Context7Integration (`context7_integration.py`)

Provides integration with Context7 API for external documentation:

**Capabilities:**
- Library ID resolution
- Documentation retrieval
- Version information
- Multi-library search

#### 4. Configuration (`config.py`)

Centralized configuration management with environment variable support:

**Configuration Options:**
- API keys (OpenAI, Anthropic, Context7)
- Search parameters (iterations, context length, timeout)
- File system settings (supported extensions)
- Logging configuration

### LangGraph Workflow

The system uses LangGraph's state graph to manage the agent workflow:

```python
@st.cache_data
def create_workflow():
    workflow = StateGraph(AgentState)

    # Add nodes
    workflow.add_node("analyze_query", agent._analyze_query)
    workflow.add_node("search_files", agent._search_files)
    workflow.add_node("search_context7", agent._search_context7)
    workflow.add_node("evaluate_results", agent._evaluate_results)
    workflow.add_node("refine_search", agent._refine_search)
    workflow.add_node("generate_answer", agent._generate_answer)

    # Define the flow
    workflow.set_entry_point("analyze_query")
    # ... edge definitions

    return workflow.compile()
```

### Search Strategy

The agent implements a human-like search strategy:

1. **Initial Analysis**: Understand the query and determine search approach
2. **Broad Search**: Search across multiple sources simultaneously
3. **Result Assessment**: Evaluate if results are sufficient
4. **Refinement**: Improve search terms based on initial results
5. **Synthesis**: Generate comprehensive answers from all sources

### Error Handling

The system includes comprehensive error handling:

- **API Failures**: Graceful fallback between OpenAI and Anthropic
- **File System Errors**: Permission and access error handling
- **Network Issues**: Timeout and retry mechanisms
- **Configuration Errors**: Validation and helpful error messages

## Usage Examples

### Basic Search

```python
from agentic_search import AgenticSearchAgent, Config

# Load configuration
config = Config.from_env()
agent = AgenticSearchAgent(config)

# Perform search
result = await agent.search(
    "How do I implement authentication in FastAPI?",
    search_paths=["./src", "./docs"]
)
print(result)
```

### Custom Search Engine Usage

```python
from agentic_search import SearchEngine, Config

config = Config.from_env()
search_engine = SearchEngine(config)

# Search for specific patterns
results = search_engine.search_files(
    query="authentication",
    search_paths=["./src"],
    file_patterns=["*.py"]
)

for result in results:
    print(f"Found in {result['file_name']}: {result['total_matches']} matches")
```

### Context7 Integration

```python
from agentic_search import Context7Integration, Config

config = Config.from_env()
context7 = Context7Integration(config)

async with context7 as ctx:
    # Search documentation
    results = await ctx.search_documentation(
        "authentication patterns",
        libraries=["fastapi", "langchain"]
    )

    for result in results:
        print(f"Library: {result['library_name']}")
        print(f"Documentation: {result['documentation'][:200]}...")
```

## Performance Considerations

### Optimization Strategies

1. **Caching**: Implement result caching for frequently searched terms
2. **Parallel Processing**: Search multiple sources concurrently
3. **Selective Reading**: Only read relevant parts of large files
4. **Batch Operations**: Process multiple files in batches

### Memory Management

- Limit context length per file match
- Use streaming for large file processing
- Implement result pagination
- Clean up temporary resources

### Rate Limiting

- Respect API rate limits
- Implement exponential backoff
- Cache API responses
- Use connection pooling

## Extending the System

### Adding New File Types

1. Extend the `SearchEngine` class:
```python
def _read_custom_format(self, file_path: Path) -> str:
    # Custom file reading logic
    pass
```

2. Update supported extensions in `Config`:
```python
supported_extensions = (".py", ".custom", ...)
```

### Custom Search Sources

1. Create a new integration class:
```python
class CustomSourceIntegration:
    async def search(self, query: str) -> List[Dict]:
        # Custom search logic
        pass
```

2. Integrate into the agent workflow:
```python
# Add to agent.py
workflow.add_node("search_custom", self._search_custom)
```

### Custom LLM Providers

1. Extend the LLM initialization:
```python
def _initialize_llm(self):
    if self.config.custom_api_key:
        return CustomLLM(api_key=self.config.custom_api_key)
    # ... existing logic
```

## Testing

### Unit Tests

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_agent.py::test_agent_initialization

# Run with coverage
pytest --cov=src tests/
```

### Integration Tests

```python
# Test end-to-end functionality
async def test_full_search_flow():
    config = Config.from_env()
    agent = AgenticSearchAgent(config)

    result = await agent.search("test query", ["./examples"])
    assert result is not None
    assert len(result) > 0
```

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "main.py"]
```

### Cloud Deployment

Considerations for cloud deployment:
- API key security (use secrets management)
- Scalability (horizontal scaling)
- Monitoring (integrate with logging services)
- Cost optimization (API usage monitoring)

## Troubleshooting

### Common Issues

1. **No results found**: Check search paths and file permissions
2. **API errors**: Verify API keys and network connectivity
3. **Memory issues**: Reduce `MAX_CONTEXT_LENGTH` or increase system memory
4. **Slow performance**: Implement caching or reduce search scope

### Debugging

Enable debug logging:
```bash
python main.py --log-level DEBUG search "query"
```

Check system resources:
```bash
# Monitor memory usage
top -p $(pgrep python)

# Check file access
ls -la /path/to/search
```

## Future Enhancements

### Planned Features

1. **Web Interface**: Browser-based search interface
2. **Plugin System**: Extensible search source plugins
3. **Semantic Search**: Vector-based similarity search
4. **Multi-language Support**: Support for non-English queries
5. **Advanced Analytics**: Search pattern analysis and insights

### Research Areas

1. **Query Understanding**: Better natural language query parsing
2. **Result Ranking**: Improved relevance scoring
3. **Contextual Awareness**: Understanding project-specific terminology
4. **Learning**: Adaptive search strategies based on user feedback
