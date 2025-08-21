# Agentic Search 🔍

An intelligent ReAct agent built with **LangGraph** that searches through your files to find answers to your questions, using advanced AI agents that think like humans. The agent uses tools like grep, file reading, and directory navigation to explore your codebase in a human-like manner.

## ✨ Features

- **ReAct Agent**: AI agent that thinks step-by-step and uses tools to search files
- **Tool-Based Search**: Uses grep, file reading, directory listing, and pagination tools
- **File Format Support**: Supports Python, JavaScript, Markdown, PDFs, Word docs, Excel files, and more
- **LangGraph Workflow**: Built on LangGraph for robust, stateful agent orchestration
- **Human-Like Search**: Agent searches files just like a human would - reading, navigating, and exploring
- **Rich CLI**: Beautiful command-line interface with progress indicators

## 🚀 Quick Start

### Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/your-org/agentic-search.git
   cd agentic-search
   ```

2. **Install uv (fast Python package manager):**
   ```bash
   # Install uv
   pip install uv

   # Verify installation
   uv --version
   ```

3. **Install dependencies with uv:**
   ```bash
   # Install the package in development mode
   uv pip install -e .

   # For development with dev dependencies
   uv pip install -e ".[dev]"
   ```

4. **Set up environment variables:**
   ```bash
   python main.py setup
   ```

   This creates a `.env.template` file. Copy it to `.env` and fill in your API keys:
   ```bash
   cp .env.template .env
   # Edit .env with your API keys
   ```

5. **Make the script executable:**
   ```bash
   chmod +x main.py
   ```

### Configuration

Add your API keys to `.env`:

```env
# OpenAI API Key (for GPT models)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (for Claude models) - Alternative to OpenAI
ANTHROPIC_API_KEY=your_anthropic_api_key_here
```

## 📖 Usage

### Basic Search

Search for information across your files:

```bash
python main.py search "How do I implement authentication in my FastAPI app?"
```

### Search Specific Paths

Search in specific directories:

```bash
python main.py search "database connection" --path ./src --path ./docs
```

### Analyze File Structure

Get insights about your project's file structure:

```bash
python main.py analyze
```

Or analyze specific paths:

```bash
python main.py analyze ./src ./docs
```



## 🏗️ Architecture

The system consists of several key components:

- **`AgenticSearchAgent`**: Main ReAct agent that thinks and acts using tools
- **`SearchTools`**: Collection of tools for file search and navigation
- **`SearchEngine`**: Handles file system search and content analysis
- **`Config`**: Configuration management for API keys and settings
- **CLI**: Rich command-line interface

### Agent Workflow

The agent follows a ReAct (Reason + Act) pattern:

1. **Think**: Analyzes the query and decides what tool to use
2. **Act**: Executes the chosen tool with appropriate parameters
3. **Observe**: Processes the tool results
4. **Repeat**: Continues thinking and acting until the answer is found

Available tools:
- **grep_search**: Search for patterns in files using regex
- **read_file_content**: Read content from specific files
- **list_directory**: List contents of directories
- **next_page/previous_page**: Navigate through long files
- **open_file**: Open files for reading
- **get_file_info**: Get metadata about files

## 📁 Project Structure

```
agentic_search/
├── src/
│   └── agentic_search/
│       ├── __init__.py
│       ├── agent.py              # Main ReAct agent
│       ├── cli.py               # Command-line interface
│       ├── config.py            # Configuration management
│       ├── search_engine.py     # File search functionality
│       └── tools.py             # Search tools for the agent
├── tests/                       # Test files
├── docs/                        # Documentation
├── examples/                    # Example usage
├── data/                        # Sample data files
├── main.py                     # Entry point
├── pyproject.toml              # Project configuration and dependencies (uv)
├── setup.py                    # Package setup (legacy)
├── .python-version             # Python version specification
├── README.md                   # This file
└── config.example.env          # Environment configuration template
```

## 🔧 Supported File Types

- **Code Files**: `.py`, `.js`, `.ts`, `.tsx`, `.jsx`, `.java`, `.cpp`, `.c`, `.go`, `.rs`
- **Documentation**: `.md`, `.txt`, `.rst`, `.adoc`
- **Data Files**: `.json`, `.yaml`, `.yml`, `.xml`, `.csv`
- **Office Documents**: `.pdf`, `.docx`, `.xlsx`
- **Web Files**: `.html`, `.css`, `.scss`
- **Config Files**: `.toml`, `.ini`, `.cfg`, `.conf`
- **Logs**: `.log`

## 🔧 How It Works

The ReAct agent searches through your files in a human-like manner:

1. **Understanding**: The agent analyzes your query to understand what you're looking for
2. **Planning**: It decides which files might contain the answer
3. **Searching**: Uses grep to search for relevant terms across files
4. **Reading**: Opens and reads promising files to find the exact information
5. **Navigating**: Uses pagination tools to read through long files
6. **Synthesizing**: Combines information from multiple files to provide a complete answer

The agent continues this process iteratively, refining its search strategy based on what it finds, just like a human would.

## ⚡ Why uv?

This project uses [uv](https://github.com/astral-sh/uv) for dependency management, which provides:

- **Speed**: Up to 10-100x faster than pip for dependency resolution
- **Reliability**: More robust dependency resolution and installation
- **Modern**: Support for modern Python packaging standards
- **Compatibility**: Drop-in replacement for pip with additional features

### uv vs pip Performance

```
pip install -r requirements.txt: ~30-60 seconds
uv pip install -e .          : ~5-10 seconds
```

## 🔧 Dependency Management

### Installing the project
```bash
# Basic installation
uv pip install -e .

# With development dependencies
uv pip install -e ".[dev]"

# Installing specific versions
uv pip install "langchain>=0.1.0"
```

### Managing virtual environments
```bash
# Create a virtual environment
uv venv

# Activate it
source .venv/bin/activate  # On Unix
.venv\Scripts\activate     # On Windows

# Install dependencies in the virtual environment
uv pip install -e .
```

## 🧪 Testing

Run tests with pytest:

```bash
# Install development dependencies
uv pip install -e ".[dev]"

# Run tests
pytest tests/
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

### Development Setup

```bash
# Clone the repository
git clone https://github.com/your-org/agentic-search.git
cd agentic-search

# Install uv if you haven't already
pip install uv

# Install in development mode with dev dependencies
uv pip install -e ".[dev]"

# Set up environment
python main.py setup

# Run code formatting
uv run black src/
uv run isort src/

# Run linting
uv run flake8 src/
```

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built with [LangGraph](https://github.com/langchain-ai/langgraph) for agent orchestration
- Powered by [LangChain](https://github.com/langchain-ai/langchain) for LLM integration
- Uses [Context7](https://context7.com) for latest documentation
- CLI interface built with [Rich](https://github.com/Textualize/rich)

## 🆘 Troubleshooting

### Common Issues

1. **No API keys configured**: Make sure your `.env` file has the required API keys
2. **Search not finding files**: Check that your search paths exist and contain the expected files
3. **Context7 not working**: Verify your Context7 API key and internet connection
4. **Memory issues**: Reduce `MAX_CONTEXT_LENGTH` in your configuration

### Getting Help

- Check the [examples/](examples/) directory for usage examples
- Review the [docs/](docs/) directory for detailed documentation
- Open an issue on GitHub for bugs or feature requests

## 🎯 Roadmap

- [ ] Web UI interface
- [ ] Plugin system for custom search sources
- [ ] Caching layer for improved performance
- [ ] Multi-language support for code search
- [ ] Integration with more documentation sources
- [ ] Advanced query understanding with NLP

---

**Happy searching! 🚀**