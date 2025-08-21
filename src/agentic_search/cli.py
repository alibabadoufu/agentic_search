"""Command-line interface for Agentic Search."""

import asyncio
import os
from pathlib import Path
from typing import List, Optional

import click
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn
from loguru import logger

from .agent import AgenticSearchAgent
from .config import Config
from .search_engine import SearchEngine
from .tools import SearchTools


console = Console()


@click.group()
@click.option(
    "--config",
    "config_path",
    type=click.Path(exists=True),
    help="Path to configuration file"
)
@click.option(
    "--log-level",
    type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"]),
    default="INFO",
    help="Logging level"
)
@click.pass_context
def cli(ctx: click.Context, config_path: Optional[str], log_level: str) -> None:
    """Agentic Search - Intelligent file and documentation search using LangGraph.

    This tool searches through your files and external documentation to find
    answers to your questions, using advanced AI agents that think like humans.
    """
    ctx.ensure_object(dict)

    # Load configuration
    try:
        config = Config.from_env()
        config.log_level = log_level
        config.validate()
        ctx.obj["config"] = config
    except Exception as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        ctx.exit(1)

    # Setup logging
    logger.remove()
    logger.add(
        console.print,
        level=log_level,
        format="<level>{level}</level>: {message}",
        colorize=True
    )


@cli.command()
@click.argument("query")
@click.option(
    "--path",
    "search_paths",
    multiple=True,
    type=click.Path(exists=True),
    help="Paths to search in (can specify multiple)"
)
@click.option(
    "--max-iterations",
    type=int,
    help="Maximum number of search iterations"
)
@click.pass_context
def search(ctx: click.Context, query: str, search_paths: List[str], max_iterations: Optional[int]) -> None:
    """Search for answers using the agentic search system."""
    config = ctx.obj["config"]

    if max_iterations:
        config.max_search_iterations = max_iterations

    if not search_paths:
        search_paths = [os.getcwd()]

    console.print(Panel.fit(
        f"[bold blue]Agentic Search[/bold blue]\n"
        f"Query: [italic]{query}[/italic]\n"
        f"Search paths: {', '.join(search_paths)}",
        title="🔍 Starting Search"
    ))

    try:
        agent = AgenticSearchAgent(config)

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Searching...", total=None)

            async def run_search():
                return await agent.search(query, list(search_paths))

            result = asyncio.run(run_search())
            progress.update(task, completed=True)

        # Display results
        console.print(Panel(
            result,
            title="📋 Answer",
            border_style="green"
        ))

    except Exception as e:
        console.print(f"[red]Error during search: {e}[/red]")
        ctx.exit(1)


@cli.command()
@click.argument("paths", nargs=-1, type=click.Path(exists=True))
@click.pass_context
def analyze(ctx: click.Context, paths: List[str]) -> None:
    """Analyze file structure and content types in the given paths."""
    config = ctx.obj["config"]

    if not paths:
        paths = [os.getcwd()]

    console.print(Panel.fit(
        f"[bold blue]File Structure Analysis[/bold blue]\n"
        f"Analyzing: {', '.join(paths)}",
        title="📊 Analysis"
    ))

    try:
        search_engine = SearchEngine(config)
        analysis = search_engine.analyze_file_structure(list(paths))

        # Display analysis results
        console.print(f"\n[bold]Summary:[/bold]")
        console.print(f"  Total files: {analysis['total_files']}")
        console.print(f"  Supported files: {analysis['supported_files']}")
        console.print(f"  Unsupported files: {analysis['unsupported_files']}")

        console.print(f"\n[bold]File types:[/bold]")
        for file_type, count in sorted(analysis['file_types'].items()):
            icon = "✅" if file_type in config.supported_extensions else "❌"
            console.print(f"  {icon} {file_type}: {count}")

        console.print(f"\n[bold]Directories:[/bold]")
        for directory in sorted(analysis['directories']):
            console.print(f"  📁 {directory}")

    except Exception as e:
        console.print(f"[red]Error during analysis: {e}[/red]")
        ctx.exit(1)





@cli.command()
@click.option(
    "--output",
    "output_path",
    type=click.Path(),
    help="Output path for environment template"
)
@click.pass_context
def setup(ctx: click.Context, output_path: Optional[str]) -> None:
    """Generate environment configuration template."""
    template = """
# Agentic Search Configuration
# Copy this to .env and fill in your API keys

# OpenAI API Key (for GPT models)
OPENAI_API_KEY=your_openai_api_key_here

# Anthropic API Key (for Claude models) - Alternative to OpenAI
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional Configuration
MAX_SEARCH_ITERATIONS=10
MAX_CONTEXT_LENGTH=8000
SEARCH_TIMEOUT=30
MAX_FILE_SIZE=10485760
LOG_LEVEL=INFO
"""

    output_path = output_path or ".env.template"

    try:
        with open(output_path, 'w') as f:
            f.write(template.strip())

        console.print(f"[green]Environment template created at: {output_path}[/green]")
        console.print("\n[bold]Next steps:[/bold]")
        console.print("1. Copy .env.template to .env")
        console.print("2. Fill in your API keys")
        console.print("3. Run the search commands!")

    except Exception as e:
        console.print(f"[red]Error creating template: {e}[/red]")
        ctx.exit(1)


if __name__ == "__main__":
    cli()
