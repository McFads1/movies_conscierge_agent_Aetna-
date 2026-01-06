"""
Test suite demonstrating prompting techniques and structured outputs.

This module tests the Concierge agent's ability to:
1. Generate specific structured outputs
2. Handle varied query types
3. Provide recommendations based on complex criteria
4. Summarize and analyze movie data
"""

import logging
import time
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from conscierge import concierge_agent
from utils.db import find_latest_enriched_db
from utils.logging_config import setup_logging

logger = logging.getLogger(__name__)


class TestCase:
    """Represents a single test case with query and expected behavior."""
    
    def __init__(self, name: str, query: str, description: str):
        self.name = name
        self.query = query
        self.description = description


# Define test cases demonstrating various prompting techniques
TEST_CASES = [
    TestCase(
        name="Structured Recommendation - Action Movies",
        query="Recommend 5 action movies with high revenue and positive sentiment. Include title, revenue tier, and sentiment for each.",
        description="Tests structured output generation with specific filtering criteria"
    ),
    
    TestCase(
        name="Complex Multi-Criteria Query",
        query="Find 5 movies that are: (1) rated above 4.0, (2) have at least 100 ratings, (3) belong to Drama or Thriller genres, and (4) have 'Adult' audience maturity. Show title, average rating, rating count, and genres.",
        description="Tests complex filtering with multiple conditions"
    ),
    
    TestCase(
        name="Thematic Analysis",
        query="Give me 5 movies with 'redemption' as a key theme. For each, show the title, key themes, and originality score.",
        description="Tests theme-based search and structured output"
    ),
    
    TestCase(
        name="Budget vs Revenue Analysis",
        query="Show me 5 movies where the revenue tier is higher than the budget tier (e.g., Low budget but High revenue). Include title, budget tier, and revenue tier.",
        description="Tests comparative analysis between fields"
    ),
    
    TestCase(
        name="Polarizing Movies",
        query="Find 5 movies with the highest rating standard deviation (most polarizing). Show title, average rating, rating count, and standard deviation.",
        description="Tests statistical analysis and ordering"
    ),
    
    TestCase(
        name="Genre Distribution",
        query="What are the top 5 most common genres in the database? Show genre and count.",
        description="Tests aggregation and counting"
    ),
    
    TestCase(
        name="Sentiment Analysis",
        query="Give me 3 examples each of movies with Positive, Negative, and Neutral sentiment. Show title and sentiment.",
        description="Tests categorical filtering and balanced output"
    ),
    
    TestCase(
        name="Originality Comparison",
        query="Show me 3 'Original' movies and 3 'Generic' movies. For each, include title, originality score, and key themes.",
        description="Tests comparison between different categorical values"
    ),
    
    TestCase(
        name="Family-Friendly Recommendations",
        query="Recommend 5 family-friendly movies (All Ages audience maturity) with high ratings (above 4.0). Show title, average rating, and key themes.",
        description="Tests audience-based filtering with quality criteria"
    ),
    
    TestCase(
        name="Revenue Tier Distribution",
        query="How many movies are in each revenue tier (Low, Medium, High, Mega-Budget)? Show the tier and count.",
        description="Tests grouping and aggregation by categorical field"
    ),
]


def run_test_case(test_case: TestCase, db_path: str) -> dict:
    """
    Execute a single test case and return results.
    
    Args:
        test_case: The test case to run
        db_path: Path to the enriched database
        
    Returns:
        Dictionary containing test results
    """
    logger.info(f"\n{'='*80}")
    logger.info(f"Test: {test_case.name}")
    logger.info(f"Description: {test_case.description}")
    logger.info(f"Query: {test_case.query}")
    logger.info(f"{'='*80}")
    
    try:
        # Run the agent with the test query
        result = concierge_agent.run_sync(test_case.query, deps=db_path)
        
        # Extract the output text from the result
        output_text = result.output if hasattr(result, 'output') else str(result)
        
        logger.info(f"\n--- RESULT ---")
        logger.info(output_text)
        logger.info(f"{'='*80}\n")
        
        return {
            "name": test_case.name,
            "query": test_case.query,
            "status": "PASSED",
            "result": output_text
        }
        
    except Exception as e:
        logger.error(f"Test failed: {e}", exc_info=True)
        return {
            "name": test_case.name,
            "query": test_case.query,
            "status": "FAILED",
            "error": str(e)
        }


def run_all_tests():
    """Run all test cases and generate a summary report."""
    setup_logging()
    
    # Find the enriched database
    db_path = find_latest_enriched_db()
    if not db_path:
        logger.error("No enriched database found. Please run the pipeline first.")
        return
    
    logger.info(f"Using database: {db_path}")
    logger.info(f"\nRunning {len(TEST_CASES)} test cases...\n")
    
    # Run all test cases
    results = []
    for i, test_case in enumerate(TEST_CASES, 1):
        logger.info(f"\n[Test {i}/{len(TEST_CASES)}]")
        result = run_test_case(test_case, db_path)
        results.append(result)
        
        # Add a small delay between tests to avoid rate limiting
        if i < len(TEST_CASES):
            time.sleep(1)
    
    # Generate summary report
    print("\n" + "="*80)
    print("TEST SUMMARY REPORT")
    print("="*80)
    
    passed = sum(1 for r in results if r["status"] == "PASSED")
    failed = sum(1 for r in results if r["status"] == "FAILED")
    
    print(f"\nTotal Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Success Rate: {(passed/len(results)*100):.1f}%")
    
    if failed > 0:
        print("\n--- FAILED TESTS ---")
        for result in results:
            if result["status"] == "FAILED":
                print(f"\n❌ {result['name']}")
                print(f"   Query: {result['query']}")
                print(f"   Error: {result['error']}")
    
    print("\n" + "="*80)


def run_single_test(test_number: int):
    """
    Run a single test case by number.
    
    Args:
        test_number: Test case number (1-indexed)
    """
    setup_logging()
    
    if test_number < 1 or test_number > len(TEST_CASES):
        logger.error(f"Invalid test number. Choose between 1 and {len(TEST_CASES)}")
        return
    
    db_path = find_latest_enriched_db()
    if not db_path:
        logger.error("No enriched database found. Please run the pipeline first.")
        return
    
    test_case = TEST_CASES[test_number - 1]
    run_test_case(test_case, db_path)


if __name__ == "__main__":
    import sys
    
    # Check if a specific test number was provided
    if len(sys.argv) > 1:
        try:
            test_num = int(sys.argv[1])
            print(f"\nRunning single test case #{test_num}...\n")
            run_single_test(test_num)
        except ValueError:
            print("Usage: python test_concierge.py [test_number]")
            print(f"Available tests: 1-{len(TEST_CASES)}")
    else:
        # Run all tests
        run_all_tests()
