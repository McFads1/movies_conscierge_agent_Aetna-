"""Main entry point for the Movie Data Pipeline application."""
import asyncio
from cli import run_cli


if __name__ == "__main__":
    asyncio.run(run_cli())
