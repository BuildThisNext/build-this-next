from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from pydantic import BaseModel, Field # Use standard pydantic import
import os
# Import load_dotenv
from dotenv import load_dotenv
from typing import List, Dict, Any
from schemas import ProblemSpace, NewsArticleInput # Import the models

# Load environment variables from .env file
load_dotenv()

llm = ChatOpenAI(model="gpt-4o") # Using a more capable model might be beneficial for structured output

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
The 'title' should be catchy and reflect the project idea.
The 'requirements' should be actionable points or key aspects highlighted in the article relevant to the potential project.
Use the provided news article's URI ('news_uri') for the 'id' field in the output JSON.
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
    input_variables=["news_title", "news_source", "news_date", "news_url", "news_body", "news_uri"], # Add news_uri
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
    print(f"Generating problem space for article: {article_data.title}")
    try:
        # Access data using attribute access on the Pydantic model
        # The keys here now match the updated input_variables
        result = problem_space_chain.invoke({
            "news_title": article_data.title or "",
            "news_source": article_data.source.title if article_data.source else "",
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
        return result
    except Exception as e:
        print(f"Error generating problem space: {e}")
        # Handle error appropriately, maybe return a default structure or raise
        # Consider logging the full traceback here for better debugging
        import traceback
        print(traceback.format_exc())
        return {"id": "error", "title": "Error Processing Article", "requirements": [str(e)]}

