# Query Movie Database Tool

Executes a read-only SQL query against the movie database.

## Database Schema

The database contains a single table named `movies_enriched` with the following columns:

- **movieId**: Unique identifier for the movie
- **title**: The title of the movie
- **genres**: A pipe-separated list of genres (e.g., 'Action|Adventure|Sci-Fi')
- **average_rating**: The average user rating for the movie
- **rating_count**: The number of user ratings the movie has received
- **rating_std_dev**: The standard deviation of the user ratings
- **sentiment**: The sentiment of the movie's overview (Positive, Negative, Neutral)
- **budget_tier**: The budget category (e.g., Low, Medium, High)
- **revenue_tier**: The revenue category (e.g., Low, Medium, High)
- **audience_maturity**: The target audience maturity level (e.g., All Ages, Teen, Adult)
- **originality**: The originality score of the plot (e.g., Generic, Familiar, Original)
- **key_themes**: A comma-separated string of key themes

## Usage

Use this tool to answer questions about movies, ratings, and themes.

**Note**: Results are limited to 100 rows maximum.
