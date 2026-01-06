import asyncio
import logging
import pandas as pd
from typing import List
from enum import Enum
from pydantic import BaseModel, Field
from openai import AsyncOpenAI
from tqdm.asyncio import tqdm_asyncio 
from utils.config import OPENAI_API_KEY
from prompts import load_prompt

logger = logging.getLogger(__name__)

try:
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
except Exception as e:
    logger.critical(f"Failed to initialize OpenAI client: {e}", exc_info=True)
    exit(1)


# --- Pydantic Models (Same as before) ---
class Sentiment(str, Enum):
    POSITIVE = "Positive"
    NEGATIVE = "Negative"
    NEUTRAL = "Neutral"

class FinancialTier(str, Enum):
    LOW = "Low"
    MEDIUM = "Medium"
    HIGH = "High"
    MEGA = "Mega-Budget"

class AudienceMaturity(str, Enum):
    ALL_AGES = "All Ages"
    TEEN = "Teen"
    ADULT = "Adult"
    MATURE = "Mature/Restricted"

class OriginalityScore(str, Enum):
    GENERIC = "Generic"
    FAMILIAR = "Familiar"
    ORIGINAL = "Original"

class MovieEnrichment(BaseModel):
    sentiment: Sentiment = Field(..., description="Tone of the movie overview.")
    budget_tier: FinancialTier = Field(..., description="Categorization of budget scale.")
    revenue_tier: FinancialTier = Field(..., description="Categorization of box office success.")
    audience_maturity: AudienceMaturity = Field(..., description="Intended target audience.")
    originality: OriginalityScore = Field(..., description="Novelty of the plot concept.")
    key_themes: List[str] = Field(..., description="Top 3-5 distinct themes.")

# --- Load prompts from external files ---
SYSTEM_PROMPT = load_prompt('enrichment_system.md')

# --- Async Enrichment Function ---
async def enrich_movie_row(row, semaphore):
    async with semaphore: 
        movie_context = (
            f"Title: {row.get('title', 'N/A')}\n"
            f"Overview: {row.get('overview', 'N/A')}\n"
            f"Budget: ${row.get('budget', 0):,}\n"
            f"Revenue: ${row.get('revenue', 0):,}\n"
            f"Genres: {row.get('genres', 'N/A')}\n"
            f"Production: {row.get('productioncompanies', 'N/A')}"
        )

        try:
            completion = await client.beta.chat.completions.parse(
                model="gpt-4o-mini",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": movie_context},
                ],
                response_format=MovieEnrichment,
            )
            return completion.choices[0].message.parsed.model_dump()
        
        except Exception as e:
            logger.error(f"Error processing '{row.get('title', 'Unknown')}': {e}", exc_info=True)
            return None

# --- Main Orchestrator ---
async def process_movies(df):
    sem = asyncio.Semaphore(10)
    tasks = [enrich_movie_row(row, sem) for _, row in df.iterrows()]
    logger.info(f"Enriching {len(df)} movies asynchronously...")
    results = await tqdm_asyncio.gather(*tasks)
    return results

def add_enrichment_to_df(original_df, enrichment_results):
    """
    Filters successful enrichment results and merges them into the original DataFrame.
    """
    successful_results = [res for res in enrichment_results if res is not None]
    if not successful_results:
        logger.warning("No successful enrichment results to combine.")
        return original_df

    enrichment_df = pd.DataFrame(successful_results)

    original_df.reset_index(drop=True, inplace=True)
    enrichment_df.reset_index(drop=True, inplace=True)

    return pd.concat([original_df, enrichment_df], axis=1)