"""
Contains LangChain components for generating problem spaces from news articles.
"""

from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import JsonOutputParser, StrOutputParser
from dotenv import load_dotenv
import traceback
from schemas import ProblemSpace, NewsArticleInput

# Load environment variables
load_dotenv()

# Initialize LLM
llm = ChatOpenAI(model="gpt-4o")

# --- Basic text processing chain ---
prompt = ChatPromptTemplate.from_template("{input_text}")
str_chain = prompt | llm | StrOutputParser()

def run_chain(text: str) -> str:
    """
    Processes the input text using the defined LangChain.
    """
    print(f"Processing text with LangChain: {text}")
    result = str_chain.invoke({"input_text": text})
    return result

# --- Problem Space Generation Chain ---
# Setup JSON Output Parser
parser = JsonOutputParser(pydantic_object=ProblemSpace)

# Create the Prompt Template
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
    input_variables=["news_title", "news_source", "news_date", "news_url", "news_body", "news_uri"],
    partial_variables={"format_instructions": parser.get_format_instructions()}
)

# Create the chain
problem_space_chain = problem_space_prompt | llm | parser

def generate_problem_space_from_news(article_data: NewsArticleInput) -> ProblemSpace:
    """
    Takes news article data and generates a ProblemSpace object using LangChain.

    Args:
        article_data: A NewsArticleInput object containing the news details.

    Returns:
        A dictionary representing the ProblemSpace object (parsed from JSON).
    """
    print(f"Generating problem space for article URI: {article_data.uri}")
    try:
        result = problem_space_chain.invoke({
            "news_title": article_data.title or "",
            "news_source": article_data.source.title if article_data.source and article_data.source.title else "Unknown Source",
            "news_date": article_data.date or "",
            "news_url": article_data.url or "",
            "news_body": article_data.body or "",
            "news_uri": article_data.uri or ""
        })
        
        if not result.get("id") and article_data.uri:
            print(f"Warning: LLM did not provide 'id', falling back to article URI: {article_data.uri}")
            result["id"] = article_data.uri
            
        if "requirements" not in result or not isinstance(result.get("requirements"), list):
            print(f"Warning: LLM did not provide 'requirements' as a list for {article_data.uri}. Setting to empty list.")
            result["requirements"] = []
            
        return result
    except Exception as e:
        print(f"Error generating problem space for article URI {article_data.uri}: {e}")
        print(traceback.format_exc())
        return {
            "id": article_data.uri or "error", 
            "title": f"Error Processing Article {article_data.uri}", 
            "requirements": [f"Processing error: {str(e)}"]
        }
