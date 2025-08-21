#!/usr/bin/env python3
"""Quick start example for Agentic Search."""

import asyncio
import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agentic_search import AgenticSearchAgent, Config


async def main():
    """Demonstrate Agentic Search functionality."""

    # Load configuration
    try:
        config = Config.from_env()
        config.validate()
    except Exception as e:
        print(f"Configuration error: {e}")
        print("\nPlease set up your .env file with API keys:")
        print("1. Copy config.example.env to .env")
        print("2. Fill in your OPENAI_API_KEY and CONTEXT7_API_KEY")
        return

    # Create agent
    agent = AgenticSearchAgent(config)

    # Example search queries
    queries = [
        "How do I implement user authentication?",
        "What database connection methods are available?",
        "How do I create API endpoints?",
        "What are the best practices for error handling?"
    ]

    print("🤖 Agentic Search Demo")
    print("=" * 50)

    for i, query in enumerate(queries, 1):
        print(f"\n🔍 Query {i}: {query}")
        print("-" * 30)

        try:
            # Perform search in the examples directory
            search_paths = [os.path.join(os.path.dirname(__file__))]

            result = await agent.search(query, search_paths)

            print(f"📋 Answer:")
            print(result)
            print()

        except Exception as e:
            print(f"❌ Error: {e}")
            print()

        # Add a small delay between queries
        if i < len(queries):
            await asyncio.sleep(1)


if __name__ == "__main__":
    asyncio.run(main())
