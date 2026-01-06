# Movie Data Pipeline

A data pipeline and interactive assistant for processing, enriching, and querying movie data using LLM-powered analysis.

## Features

- **Data Processing**: Fetch and merge movie and ratings data
- **LLM Enrichment**: Enrich movie metadata with sentiment, themes, audience maturity, and more
- **Interactive Concierge**: Natural language query interface for movie data exploration
- **Structured Outputs**: Pydantic-based validation for consistent enrichment results

## Project Structure

```
CVS/
├── src/
│   ├── prompts/           # LLM prompts (externalized for easy iteration)
│   ├── utils/             # Utility modules (config, logging, database)
│   ├── cli.py             # Command-line interface
│   ├── conscierge.py      # Interactive movie data assistant
│   ├── data_enrichment.py # LLM-based enrichment logic
│   ├── data_processing.py # Data fetching and merging
│   ├── pipeline.py        # Main pipeline orchestration
│   └── main.py            # Entry point
├── tests/
│   └── test_concierge.py  # Test suite for prompting techniques
├── db/                    # SQLite databases
├── Dockerfile             # Docker configuration
└── requirements.txt       # Python dependencies
```

## Setup

### Prerequisites

- Python 3.11+
- OpenAI API key

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd CVS
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

## Usage

### Running Locally

```bash
python src/main.py
```

### Menu Options

1. **Process & Enrich (or Resample) Data**
   - Fetches movie and ratings data
   - Generates a sample of 100 movies
   - Enriches with LLM-generated metadata
   - Saves to `db/movies_ratings_enriched_*.db`

2. **Launch Concierge**
   - Interactive natural language query interface
   - Ask questions about movies, ratings, themes, etc.
   - Powered by GPT-4o with SQL tool calling

3. **Exit**

### Running Tests

```bash
# Run all tests
python tests/test_concierge.py

# Run specific test
python tests/test_concierge.py 3
```

## Docker Usage

### Build Image

```bash
docker build -t movie-pipeline .
```

### Run Container

```bash
docker run -it movie-pipeline
```

**Note**: Make sure your `.env` file is configured before building the Docker image.

## Enrichment Fields

The pipeline enriches movies with the following metadata:

- **Sentiment**: Positive, Negative, or Neutral (based on overview)
- **Budget Tier**: Low (<$10M), Medium ($10M-$50M), High ($50M-$150M), Mega (>$150M)
- **Revenue Tier**: Same scale as budget tier
- **Audience Maturity**: All Ages, Teen, Adult, or Mature/Restricted
- **Originality**: Generic, Familiar, or Original
- **Key Themes**: 3-5 distinct themes extracted from the plot

## Example Queries (Concierge)

- "Recommend 5 action movies with high revenue and positive sentiment"
- "Find movies with 'redemption' as a key theme"
- "Show me polarizing movies with high rating standard deviation"
- "What are the top 5 most common genres?"
- "Give me family-friendly movies with ratings above 4.0"

## Architecture

### Data Flow

```
Raw Data (movies.db, ratings.db)
    ↓
Merge & Filter (>50 ratings)
    ↓
Sample (100 movies)
    ↓
LLM Enrichment (GPT-4o-mini)
    ↓
Enriched Database (movies_ratings_enriched_*.db)
    ↓
Concierge (GPT-4o + SQL tool)
```

### Key Technologies

- **Pydantic AI**: Agent framework with structured outputs
- **OpenAI API**: GPT-4o for Concierge, GPT-4o-mini for enrichment
- **SQLite**: Database storage
- **Pandas**: Data processing
- **asyncio**: Concurrent enrichment processing

## Prompts

Prompts are externalized to `src/prompts/` for easy iteration:

- `concierge_system.md`: System prompt for the Concierge agent
- `enrichment_system.md`: System prompt for movie enrichment

