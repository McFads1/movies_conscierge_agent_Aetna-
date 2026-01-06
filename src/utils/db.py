import logging
import os
import sqlite3
from .config import DB_DIR

logger = logging.getLogger(__name__)

def _prepare_df_for_sqlite(df):
    """
    Converts list-like columns into comma-separated strings for SQLite compatibility.
    """
    df_copy = df.copy()
    for col in df_copy.columns:
        # Check if the first non-null element is a list
        if df_copy[col].dropna().apply(isinstance, args=(list,)).any():
            logger.info(f"Converting list column '{col}' to string for DB save.")
            df_copy[col] = df_copy[col].apply(lambda x: ','.join(map(str, x)) if isinstance(x, list) else x)
    return df_copy

def find_latest_enriched_db():
    """Finds the most recently created enriched database file."""
    try:
        enriched_dbs = [f for f in os.listdir(DB_DIR) if f.startswith('movies_ratings_enriched_') and f.endswith('.db')]
        if not enriched_dbs:
            return None
        latest_db = max(enriched_dbs, key=lambda f: os.path.getmtime(os.path.join(DB_DIR, f)))
        return os.path.join(DB_DIR, latest_db)
    except FileNotFoundError:
        return None

def save_df_to_db(df):
    """
    Saves a DataFrame to a new, uniquely named SQLite database file.
    """
    # Find the next available number for the database file
    existing_dbs = [f for f in os.listdir(DB_DIR) if f.startswith('movies_') and f.endswith('.db')]
    next_item = len(existing_dbs) + 1
    db_path = os.path.join(DB_DIR, f"movies_ratings_enriched_{next_item}.db")
    
    logger.info(f"Saving DataFrame to {db_path}...")
    prepared_df = _prepare_df_for_sqlite(df)
    prepared_df.to_sql(f'movies_enriched', con=sqlite3.connect(db_path), if_exists='replace', index=False)
    logger.info("Save complete.")
