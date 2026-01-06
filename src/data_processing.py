import logging
import os
import sqlite3
import pandas as pd
from utils.config import DB_DIR, MOVIES_DB_PATH, RATINGS_DB_PATH
from utils.db import save_df_to_db

logger = logging.getLogger(__name__)

def fetch_movies_and_ratings_dataframe():
    movies_df = None
    ratings_df = None

    if not os.path.exists(MOVIES_DB_PATH):
        raise FileNotFoundError(f"Movies database not found at: {MOVIES_DB_PATH}")
    if not os.path.exists(RATINGS_DB_PATH):
        raise FileNotFoundError(f"Ratings database not found at: {RATINGS_DB_PATH}")

    try:
        with sqlite3.connect(MOVIES_DB_PATH) as con_movies:
            movies_df = pd.read_sql_query("SELECT * FROM movies", con_movies)
            logger.info(f"Successfully loaded {len(movies_df)} movies.")

        with sqlite3.connect(RATINGS_DB_PATH) as con_ratings:
            ratings_df = pd.read_sql_query("SELECT * FROM ratings", con_ratings)
            logger.info(f"Successfully loaded {len(ratings_df)} ratings.")
            
        return movies_df, ratings_df

    except Exception as e:
        logger.error(f"An error occurred while fetching data: {e}", exc_info=True)
        raise


def merge_movies_and_ratings_data(movies_df, ratings_df):
    logger.info("Merging movie and rating data")
    
    rating_summary = ratings_df.groupby('movieId').agg(
        average_rating=('rating', 'mean'),
        rating_count=('rating', 'count'),
        rating_std_dev=('rating', 'std')  # Calculate standard deviation
    ).reset_index()

    # left merge to keep all movies, even those without ratings
    merged_df = pd.merge(movies_df, rating_summary, on='movieId', how='left')

    logger.info(f"Merge complete. New DataFrame shape: {merged_df.shape}")
    return merged_df


def get_movies_with_ratings(df, min_ratings=50):
    """
    Filter movies to only include those with a minimum number of ratings.
    
    Args:
        df: DataFrame with movie data including rating_count column
        min_ratings: Minimum number of ratings required (default: 50)
    
    Returns:
        Filtered DataFrame with movies that have at least min_ratings ratings
    """
    initial_count = len(df)
    filtered_df = df[df['rating_count'] >= min_ratings].copy()
    filtered_count = len(filtered_df)
    
    logger.info(f"Filtered movies: {initial_count} -> {filtered_count} (min {min_ratings} ratings)")
    return filtered_df


def display_top_movies(df):
    """Displays the top 5 movies for different metrics."""
    logger.info("Top 5 Movies by Average Rating (min. 100 ratings):")
    logger.info(f"\n{df[df['rating_count'] >= 100].sort_values(by='average_rating', ascending=False).head(5)[['title', 'average_rating', 'rating_count']].to_string()}")

    logger.info("Top 5 Movies by Rating Count:")
    logger.info(f"\n{df.sort_values(by='rating_count', ascending=False).head(5)[['title', 'average_rating', 'rating_count']].to_string()}")

    logger.info("Top 5 Most Polarizing Movies (Highest Std Dev, min. 100 ratings):")
    logger.info(f"\n{df[df['rating_count'] >= 100].sort_values(by='rating_std_dev', ascending=False).head(5)[['title', 'average_rating', 'rating_std_dev', 'rating_count']].to_string()}")


def generate_sample_df(df, count=100):
    if len(df) < count:
        logger.warning(f"DataFrame has fewer than {count} rows ({len(df)}). Using all rows for sample.")
        return df.copy()
    return df.sample(n=count, random_state=42)