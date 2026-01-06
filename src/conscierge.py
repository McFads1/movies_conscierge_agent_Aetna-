import logging
import os
import sqlite3
import pandas as pd
from pydantic_ai import Agent, RunContext
from utils.config import DB_DIR, OPENAI_API_KEY
from utils.db import find_latest_enriched_db
from utils.logging_config import setup_logging
from prompts import load_prompt

logger = logging.getLogger(__name__)

# --- 1. Define the Agent Globally ---
if not os.environ.get("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY

# Maximum number of rows to return from database queries
MAX_RESULT_ROWS = 100

concierge_agent = Agent(
    'openai:gpt-4o',
    deps_type=str,
    system_prompt=load_prompt('concierge_system.md')
)

# --- 2. Register the Tool ---
@concierge_agent.tool
def query_movie_database(ctx: RunContext[str], sql_query: str) -> str:
    """
    Executes a read-only SQL query against the movie database.
    The database contains a single table named 'movies_enriched' with the following columns:
    - movieId: Unique identifier for the movie.
    - title: The title of the movie.
    - genres: A pipe-separated list of genres (e.g., 'Action|Adventure|Sci-Fi').
    - average_rating: The average user rating for the movie.
    - rating_count: The number of user ratings the movie has received.
    - rating_std_dev: The standard deviation of the user ratings.
    - sentiment: The sentiment of the movie's overview (Positive, Negative, Neutral).
    - budget_tier: The budget category (e.g., Low, Medium, High).
    - revenue_tier: The revenue category (e.g., Low, Medium, High).
    - audience_maturity: The target audience maturity level (e.g., All Ages, Teen, Adult).
    - originality: The originality score of the plot (e.g., Generic, Familiar, Original).
    - key_themes: A comma-separated string of key themes.
    Use this tool to answer questions about movies, ratings, and themes.
    Results are limited to 100 rows maximum.
    """
    db_path = ctx.deps
    logger.info(f"Executing SQL query: {sql_query}")
    
    # --- URI Mode Setup for Windows ---
    # 1. Get absolute path
    abs_path = os.path.abspath(db_path)
    # 2. Normalize slashes for URI (Windows uses backslashes, URIs need forward)
    abs_path = abs_path.replace('\\', '/')
    # 3. Construct URI with Read-Only mode (?mode=ro)
    # The triple slash (file:///) is required for absolute paths
    if not abs_path.startswith('/'):
        uri_path = f"file:///{abs_path}?mode=ro"
    else:
        uri_path = f"file:{abs_path}?mode=ro"

    try:
        # uri=True enables the mode=ro flag
        with sqlite3.connect(uri_path, uri=True, timeout=10.0) as con:
            df = pd.read_sql_query(sql_query, con)
            
            if df.empty:
                return "Query returned no results."
            
            # Limit result size to prevent context overflow
            row_count = len(df)
            if row_count > MAX_RESULT_ROWS:
                df = df.head(MAX_RESULT_ROWS)
                logger.info(f"Result truncated from {row_count} to {MAX_RESULT_ROWS} rows")
                header = f"Query returned {row_count} rows (showing first {MAX_RESULT_ROWS}):\n\n"
            else:
                header = ""

            # Return as CSV to save tokens (vs to_string alignment)
            return header + df.to_csv(index=False)
            
    except sqlite3.OperationalError as e:
        # Handle write attempts specifically
        if "attempt to write a readonly database" in str(e):
            logger.warning(f"Blocked write attempt: {sql_query}")
            return "Security Error: The database is in Read-Only mode. You cannot use INSERT, UPDATE, DELETE, or DROP."
        
        logger.error(f"Database operational error: {e}", exc_info=True)
        return f"Database error: {e}. Please check your query syntax."
        
    except Exception as e:
        logger.error(f"Database query failed: {e}", exc_info=True)
        return f"Error executing query: {e}"


async def run_concierge():
    """Initializes the Concierge agent and starts an interactive session."""
    setup_logging()
    logger.info("Initializing the Concierge...")

    db_path = find_latest_enriched_db()
    if not db_path:
        logger.error("No enriched database found. Please run the main pipeline first.")
        return

    logger.info(f"Using database: {db_path}")

    print("\n--- Welcome to the Concierge ---")
    print(f"Connected to: {os.path.basename(db_path)}")
    print("Ask me anything about the movie data. Type 'exit' to end.")

    while True:
        try:
            prompt = input("\nYour question: ")
            if prompt.lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            
            # --- 3. Run the Agent ---
            # We pass the db_path string as 'deps'
            result = await concierge_agent.run(prompt, deps=db_path)
            
            print(f"\nConcierge: {result.output}")

        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            break
        except Exception as e:
            logger.error(f"An error occurred during query: {e}", exc_info=True)
            print(f"Error: {e}")