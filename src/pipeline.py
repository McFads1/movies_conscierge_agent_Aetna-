"""Data pipeline functions for processing and enriching movie data."""
import logging
import pandas as pd
from data_processing import (
    fetch_movies_and_ratings_dataframe,
    merge_movies_and_ratings_data,
    get_movies_with_ratings,
    generate_sample_df
)
from utils.db import save_df_to_db
from data_enrichment import process_movies, add_enrichment_to_df

logger = logging.getLogger(__name__)


async def process_and_enrich_data():
    """Process raw data and enrich it with LLM-generated attributes."""
    logger.info("Starting data pipeline")
    
    try:
        # 1. Fetch and merge initial data
        movies_df, ratings_df = fetch_movies_and_ratings_dataframe()
        merged_df = merge_movies_and_ratings_data(movies_df, ratings_df)
        merged_df = get_movies_with_ratings(merged_df) #more than 50 ratings
        # 2. Generate a sample for enrichment
        sample_df = generate_sample_df(merged_df, 100)
        logger.info(f"Generated a sample of {len(sample_df)} movies for enrichment")

        # 3. Enrich the sample data using the LLM
        enrichment_results = await process_movies(sample_df)

        # 4. Combine enriched data with original sample data
        enriched_df = add_enrichment_to_df(sample_df, enrichment_results)
        logger.info(f"Enriched data combined. Final shape: {enriched_df.shape}")

        # 5. Save the final DataFrame
        logger.info("Saving enriched DataFrame to new database")
        save_df_to_db(enriched_df)
        logger.info("Pipeline finished successfully!")

    except FileNotFoundError as e:
        logger.error(f"{e}")
        logger.info("Pipeline halted.")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        logger.info("Pipeline halted.")


async def resample_and_enrich():
    """Resample the merged data and re-run enrichment with a new sample."""
    logger.info("Resampling and re-enriching data")
    
    try:
        # 1. Fetch and merge initial data
        movies_df, ratings_df = fetch_movies_and_ratings_dataframe()
        merged_df = merge_movies_and_ratings_data(movies_df, ratings_df)
        merged_df = get_movies_with_ratings(merged_df)
        
        # 2. Generate a NEW sample for enrichment (different random sample)
        sample_df = generate_sample_df(merged_df, 100)
        logger.info(f"Generated a new sample of {len(sample_df)} movies for enrichment")

        # 3. Enrich the sample data using the LLM
        enrichment_results = await process_movies(sample_df)

        # 4. Combine enriched data with original sample data
        enriched_df = add_enrichment_to_df(sample_df, enrichment_results)
        logger.info(f"Enriched data combined. Final shape: {enriched_df.shape}")

        # 5. Save the final DataFrame
        logger.info("Saving enriched DataFrame to new database")
        save_df_to_db(enriched_df)
        logger.info("Resampling and enrichment finished successfully!")

    except FileNotFoundError as e:
        logger.error(f"{e}")
        logger.info("Resampling halted.")
    except Exception as e:
        logger.error(f"An unexpected error occurred: {e}", exc_info=True)
        logger.info("Resampling halted.")
