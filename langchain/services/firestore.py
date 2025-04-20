"""
Handles interactions with the Firestore database.
"""

import os
from typing import Dict, Any, Optional
import traceback
from dotenv import load_dotenv
from google.cloud import firestore
from google.cloud.firestore_v1.field_path import FieldPath
from google.cloud.firestore import Client, Query

# Load environment variables
load_dotenv()

# Global Firestore client
db = None

def init_firestore() -> Optional[Client]:
    """
    Initialize the Firestore client using credentials from environment variables.
    
    Returns:
        The Firestore client or None if initialization fails.
    """
    global db
    if db:
        return db
    
    try:
        # Ensure newlines are handled correctly in private key
        private_key = os.getenv("FIREBASE_PRIVATE_KEY", "").replace("\\n", "\n")
        credentials_dict = {
            "type": "service_account",
            "project_id": os.getenv("FIREBASE_PROJECT_ID"),
            "private_key": private_key,
            "client_email": os.getenv("FIREBASE_CLIENT_EMAIL"),
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": os.getenv("FIREBASE_CLIENT_X509_CERT_URL")
        }
        
        # Basic validation
        if not credentials_dict["project_id"] or not credentials_dict["private_key"] or not credentials_dict["client_email"]:
            raise ValueError("Missing required Firebase credentials in environment variables")

        db = firestore.Client.from_service_account_info(credentials_dict)
        print("Firestore client initialized successfully.")
        return db
    except Exception as e:
        print(f"Error initializing Firestore client: {e}")
        print(traceback.format_exc())
        return None

def fetch_latest_news_document() -> Optional[Dict[str, Any]]:
    """
    Fetches the most recent document from the 'raw-news' collection.
    
    Returns:
        The document data or None if fetching fails.
    """
    client = init_firestore()
    if not client:
        print("Firestore client not initialized. Cannot fetch news.")
        return None

    print("Fetching latest news document from Firestore...")
    try:
        docs_ref = client.collection('raw-news').order_by(
            FieldPath.document_id(), direction=Query.DESCENDING
        ).limit(1)
        docs = list(docs_ref.stream())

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

def save_problem_space(problem_space: Dict[str, Any]) -> bool:
    """
    Saves a problem space to the 'probsp-stage-1' collection.
    
    Args:
        problem_space: The problem space data to save.
        
    Returns:
        True if successful, False otherwise.
    """
    client = init_firestore()
    if not client:
        print("Firestore client not initialized. Cannot save problem space.")
        return False
        
    problem_space_id = problem_space.get("id")
    if not problem_space_id:
        print("Cannot save problem space: missing 'id' field.")
        return False
        
    try:
        # Convert problems to serializable format if they are Pydantic models
        if "problems" in problem_space and isinstance(problem_space["problems"], list):
            serialized_problems = []
            for problem in problem_space["problems"]:
                if hasattr(problem, "model_dump"):  # Pydantic v2
                    serialized_problems.append(problem.model_dump())
                elif hasattr(problem, "dict"):  # Pydantic v1
                    serialized_problems.append(problem.dict())
                else:
                    serialized_problems.append(problem)  # Already dict
            problem_space["problems"] = serialized_problems
        
        doc_ref = client.collection('probsp-stage-1').document(problem_space_id)
        doc_ref.set(problem_space)
        print(f"Successfully saved problem space with ID: {problem_space_id}")
        return True
    except Exception as e:
        print(f"Error saving problem space with ID {problem_space_id} to Firestore: {e}")
        print(traceback.format_exc())
        return False
