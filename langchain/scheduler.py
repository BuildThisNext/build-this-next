"""
Handles periodic execution of news processing tasks.
"""

import time
from typing import Dict, Any, List
import traceback
from schemas import NewsArticleInput
from chains.problem_space import generate_problem_space_from_news
from services.firestore import fetch_latest_news_document, save_problem_space

def process_news_document(doc_data: Dict[str, Any]) -> int:
    """
    Processes a news document, generating problem spaces for each article.
    
    Args:
        doc_data: The document data containing news articles.
        
    Returns:
        The number of successfully processed articles.
    """
    if not doc_data or 'data' not in doc_data:
        print("Invalid or empty document data received.")
        return 0

    articles = doc_data.get('data', [])
    original_count = doc_data.get('metadata', {}).get('originalArticleCount', len(articles))
    stored_count = doc_data.get('metadata', {}).get('storedArticleCount', len(articles))
    fetched_at = doc_data.get('fetchedAt', 'N/A')

    print(f"Processing document fetched at {fetched_at}. Stored articles: {stored_count}/{original_count}")

    generated_count = 0
    saved_count = 0
    
    for article in articles:
        try:
            # Convert to NewsArticleInput model
            article_input = NewsArticleInput(
                uri=article.get('uri'),
                url=article.get('url'),
                title=article.get('title'),
                body=article.get('body'),
                source=article.get('source'),
                date=article.get('date'),
                time=article.get('time', ''),
                sentiment=article.get('sentiment')
            )
            
            # Skip articles with missing essential data
            if not article_input.uri or not article_input.body:
                print(f"Skipping article due to missing URI or body: {article.get('title', 'No Title')}")
                continue

            # Generate problem space
            problem_space = generate_problem_space_from_news(article_input)
            generated_count += 1

            # Save to Firestore
            if save_problem_space(problem_space):
                saved_count += 1
                
            # Delay between LLM calls to avoid rate limits
            time.sleep(1)
            
        except Exception as e:
            print(f"Error processing article (URI: {article.get('uri', 'N/A')}): {e}")
            print(traceback.format_exc())
            continue

    print(f"Finished processing document. Generated {generated_count} problem spaces, saved {saved_count} to 'probsp-stage-1'.")
    return saved_count

def run_periodically(interval_seconds: int = 3600):
    """
    Runs the news fetching and processing logic periodically.
    
    Args:
        interval_seconds: The interval between processing runs in seconds.
    """
    print(f"Starting periodic execution every {interval_seconds} seconds...")
    
    while True:
        print("-" * 20)
        print(f"Running periodic check at {time.strftime('%Y-%m-%d %H:%M:%S')}")
        
        latest_doc_data = fetch_latest_news_document()
        if latest_doc_data:
            process_news_document(latest_doc_data)
        else:
            print("No new document data to process.")

        print(f"Sleeping for {interval_seconds} seconds...")
        time.sleep(interval_seconds)

if __name__ == "__main__":
    run_periodically(interval_seconds=300)
