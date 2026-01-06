"""Command-line interface for the Movie Data Pipeline."""
import asyncio
import logging
import sys
from utils.logging_config import setup_logging
from pipeline import process_and_enrich_data
from conscierge import run_concierge
from utils.db import find_latest_enriched_db

logger = logging.getLogger(__name__)


def display_menu(has_enriched_db: bool):
    """Display the CLI menu options."""
    menu = """
==================================================
Movie Data Pipeline - Main Menu
==================================================

1. Process & Enrich (or Resample) Data
   - Fetch, merge, and enrich movie data with LLM

2. Launch Concierge
   - Interactive movie data assistant"""
    
    if not has_enriched_db:
        menu += " (requires enriched database)"
    
    menu += """

3. Exit

==================================================
"""
    print(menu)


async def run_cli():
    """Main CLI entry point."""
    setup_logging()
    
    while True:
        has_enriched_db = find_latest_enriched_db() is not None
        display_menu(has_enriched_db)
        
        try:
            choice = input("\nSelect an option (1-3): ").strip()
            
            if choice == '1':
                print("\n[Processing & Enriching Data...]\n")
                await process_and_enrich_data()
                input("\nPress Enter to return to menu...")
                
            elif choice == '2':
                if has_enriched_db:
                    print("\n[Launching Concierge...]\n")
                    await run_concierge()
                    print("\n[Concierge session ended]")
                    input("\nPress Enter to return to menu...")
                else:
                    print("\n❌ Please run 'Process & Enrich Data' first to create an enriched database.")
                    input("\nPress Enter to return to menu...")
                
            elif choice == '3':
                print("\nExiting. Goodbye!")
                sys.exit(0)
                
            else:
                print("\n❌ Invalid option. Please select 1-3.")
                
        except (KeyboardInterrupt, EOFError):
            print("\n\nExiting. Goodbye!")
            sys.exit(0)
        except Exception as e:
            logger.error(f"An error occurred: {e}", exc_info=True)
            print(f"\n❌ Error: {e}")
            input("\nPress Enter to return to menu...")


if __name__ == "__main__":
    asyncio.run(run_cli())
