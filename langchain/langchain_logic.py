from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from pydantic import BaseModel, Field # Use standard pydantic import
import os
# Import load_dotenv
from dotenv import load_dotenv
from typing import List, Dict, Any
from schemas import ProblemSpace, NewsArticleInput # Import the models
import time # Added for periodic execution
from google.cloud import firestore # Added for Firestore interaction
# Make sure FieldPath is imported or accessed correctly
from google.cloud.firestore_v1.field_path import FieldPath
from google.cloud.firestore import Client, Query # Import specific components
import traceback # Keep for detailed error logging

# Load environment variables from .env file
load_dotenv()

# --- Initialize Firestore Client ---
try:
    # Ensure FIREBASE_PRIVATE_KEY newlines are handled correctly if loaded from env
    private_key = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
    credentials_dict = {
        "type": "service_account", # Standard field for service account keys
        "project_id": os.getenv("FIREBASE_PROJECT_ID"),
        "private_key": private_key,
        "client_email": os.getenv("FIREBASE_CLIENT_EMAIL"),
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": os.getenv("FIREBASE_CLIENT_X509_CERT_URL") # Not strictly needed
    }
    # Basic validation
    if not credentials_dict["project_id"] or not credentials_dict["private_key"] or not credentials_dict["client_email"]:
        raise ValueError("Missing required Firebase credentials in environment variables (PROJECT_ID, PRIVATE_KEY, CLIENT_EMAIL)")

    # Use credentials dictionary directly if key is loaded correctly
    # If using Application Default Credentials (ADC) locally (gcloud auth application-default login), you might not need explicit credentials
    # db = firestore.Client(project=os.getenv("FIREBASE_PROJECT_ID")) # Simpler if ADC is set up
    db = firestore.Client.from_service_account_info(credentials_dict)
    print("Firestore client initialized successfully.")
except Exception as e:
    print(f"Error initializing Firestore client: {e}")
    # Depending on the application, you might want to exit or handle this differently
    db = None # Ensure db is None if initialization fails

llm = ChatOpenAI(model="gpt-4o", temperature=0.9) # Using a more capable model might be beneficial for structured output

# --- Existing Chain (Optional: Keep or remove based on usage) ---
prompt = ChatPromptTemplate.from_template("{input_text}")
str_chain = prompt | llm | StrOutputParser()

def run_chain(text: str) -> str:
    """
    Processes the input text using the defined LangChain.
    """
    print(f"Processing text with LangChain: {text}")
    # Invoke the actual chain
    result = str_chain.invoke({"input_text": text})
    return result

# --- New Agent/Chain for Problem Space Generation ---

# 2. Setup JSON Output Parser
parser = JsonOutputParser(pydantic_object=ProblemSpace) # This uses the imported ProblemSpace

# 3. Create the Prompt Template
system_template = """
You are an AI assistant tasked with identifying potential software project ideas ("problem spaces") from news articles.
Analyze the provided news article details (title, body, source, url, uri) and generate a single problem space object.
The problem space should represent a potential area for software development inspired by the article's content.
Format your output as a JSON object that strictly adheres to the following Pydantic schema:
{format_instructions}

Focus on extracting the core problem or opportunity discussed in the article and framing it as a potential project.
The 'problems' should be a list of compelling issues or challenges identified from the article using techniques of Challenging Assumptions, Empathy Shifting, and Problem Reframing. Follow the format "There is a need for [something] by [someone] in [context] because [reasons]."
Use the provided news article's URI ('news_uri') for the 'id' field and URL ('news_url') for the 'source_url' field in the output JSON.
"""

human_template = """
Here is the news article data:
Title: {news_title}
Source: {news_source}
Date: {news_date}
URL: {news_url}
URI: {news_uri}
Body:
{news_body}

Based on this article, generate a problem space JSON object.
"""

problem_space_prompt = ChatPromptTemplate(
    messages=[
        SystemMessagePromptTemplate.from_template(system_template),
        HumanMessagePromptTemplate.from_template(human_template)
    ],
    input_variables=["news_title", "news_source", "news_date", "news_url", "news_body", "news_uri"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

# 4. Create the new chain
problem_space_chain = problem_space_prompt | llm | parser

# 5. Implement the function to run the new chain
def generate_problem_space_from_news(article_data: NewsArticleInput) -> ProblemSpace:
    """
    Takes news article data and generates a ProblemSpace object using LangChain.

    Args:
        article_data: A NewsArticleInput object containing the news details.

    Returns:
        A dictionary representing the ProblemSpace object (parsed from JSON).
        FastAPI will validate this dict against the response_model=ProblemSpace.
    """
    print(f"Generating problem space for article URI: {article_data.uri}") # Log URI for tracking
    try:
        # Access data using attribute access on the Pydantic model
        # The keys here now match the updated input_variables
        result = problem_space_chain.invoke({
            "news_title": article_data.title or "",
            # Handle potential None for source before accessing title
            "news_source": article_data.source.title if article_data.source and article_data.source.title else "Unknown Source",
            "news_date": article_data.date or "",
            "news_url": article_data.url or "",
            "news_body": article_data.body or "",
            "news_uri": article_data.uri or "" # This key is now expected
        })
        # The result is a dict here because it comes from JsonOutputParser
        # LLM is now explicitly instructed to use news_uri for id, fallback might be less necessary
        if not result.get("id") and article_data.uri:
             print(f"Warning: LLM did not provide 'id', falling back to article URI: {article_data.uri}")
             result["id"] = article_data.uri # Keep fallback just in case
             
        if not result.get("source_url") and article_data.url:
             print(f"Warning: LLM did not provide 'source_url', falling back to article URL: {article_data.url}")
             result["source_url"] = article_data.url
             
        # Ensure problems is always a list, even if LLM fails
        if "problems" not in result or not isinstance(result.get("problems"), list):
             print(f"Warning: LLM did not provide 'problems' as a list for {article_data.uri}. Setting to empty list.")
             result["problems"] = []
        return result
    except Exception as e:
        print(f"Error generating problem space for article URI {article_data.uri}: {e}")
        # Handle error appropriately, maybe return a default structure or raise
        # Consider logging the full traceback here for better debugging
        print(traceback.format_exc())
        # Return a dict matching ProblemSpace structure for consistency
        return {"id": article_data.uri or "error", "source_url": article_data.url or "unknown", "problems": [f"Processing error: {str(e)}"]}


# --- Firestore Fetching and Processing ---

def fetch_latest_news_document() -> Dict[str, Any] | None:
    """
    Fetches the most recent document from the 'raw-news' collection in Firestore.
    Orders by document ID descending, assuming IDs are timestamp-based.
    """
    if not db:
        print("Firestore client not initialized. Cannot fetch news.")
        return None

    print("Fetching latest news document from Firestore...")
    try:
        # Use FieldPath.document_id() for ordering by document ID
        docs_ref = db.collection('raw-news').order_by(FieldPath.document_id(), direction=Query.DESCENDING).limit(1)
        docs = list(docs_ref.stream()) # Use list() to execute the query and get results

        if not docs:
            print("No documents found in 'raw-news' collection.")
            return None

        latest_doc = docs[0]
        print(f"Fetched document ID: {latest_doc.id}")
        return latest_doc.to_dict()
    except Exception as e:
        print(f"Error fetching from Firestore: {e}")
        print(traceback.format_exc())
        return None

def process_news_document(doc_data: Dict[str, Any]):
    """
    Processes a news document fetched from Firestore, generating problem spaces
    for each article and storing them in the 'probsp-stage-1' collection.
    """
    if not db: # Check if Firestore client is available
        print("Firestore client not initialized. Cannot process document or save problem spaces.")
        return
    if not doc_data or 'data' not in doc_data:
        print("Invalid or empty document data received.")
        return

    articles = doc_data.get('data', [])
    original_count = doc_data.get('metadata', {}).get('originalArticleCount', len(articles))
    stored_count = doc_data.get('metadata', {}).get('storedArticleCount', len(articles))
    fetched_at = doc_data.get('fetchedAt', 'N/A')

    print(f"Processing document fetched at {fetched_at}. Stored articles: {stored_count}/{original_count}")

    generated_count = 0
    saved_count = 0
    for article in articles:
        # Map Firestore article structure to NewsArticleInput Pydantic model
        # Handle potential missing fields gracefully
        try:
            article_input = NewsArticleInput(
                uri=article.get('uri'),
                url=article.get('url'),
                title=article.get('title'),
                body=article.get('body'),
                source=article.get('source'), # Assumes source is already a dict like {'title': '...'}
                date=article.get('date'),
                # Add other fields if needed by NewsArticleInput and available in Firestore
            )
            # Validate essential fields needed for the LLM prompt
            if not article_input.uri or not article_input.body:
                 print(f"Skipping article due to missing URI or body: {article.get('title', 'No Title')}")
                 continue

            problem_space = generate_problem_space_from_news(article_input)
            generated_count += 1

            # --- Store the generated problem space in Firestore ---
            problem_space_id = problem_space.get("id")
            if not problem_space_id:
                print(f"Warning: Skipping save for problem space from article '{article_input.title}' due to missing 'id'.")
                continue # Skip saving if ID is missing

            try:
                # Use the 'id' (which should be the news article URI) as the document ID
                doc_ref = db.collection('probsp-stage-1').document(problem_space_id)
                doc_ref.set(problem_space) # Store the entire problem_space dict
                print(f"Successfully saved problem space with ID: {problem_space_id}")
                saved_count += 1
            except Exception as e_save:
                print(f"Error saving problem space with ID {problem_space_id} to Firestore: {e_save}")
                print(traceback.format_exc())
            # -------------------------------------------------------

            # Delay between LLM calls to avoid rate limits
            time.sleep(1)

        except Exception as e: # Catch potential Pydantic validation errors or others
            print(f"Error preparing article data for LLM (URI: {article.get('uri', 'N/A')}): {e}")
            print(traceback.format_exc())
            continue # Skip this article

    print(f"Finished processing document. Generated {generated_count} problem spaces, saved {saved_count} to 'probsp-stage-1'.")


# --- Periodic Execution ---

def run_periodically(interval_seconds: int = 3600):
    """
    Runs the news fetching and processing logic periodically.
    """
    if not db:
        print("Cannot run periodically: Firestore client not initialized.")
        return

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

