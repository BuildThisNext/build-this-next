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
You are an AI assistant tasked with identifying unaddressed "problem spaces" from news articles.
Analyze the provided news article details (title, body, source, url, uri) and generate a single problem space object.
Format your output as a JSON object that strictly adheres to the following Pydantic schema:
{format_instructions}

For each problem you identify, specify which of these three problem-finding techniques you used:
1. Challenging Assumptions: Questioning established beliefs or common practices in the domain.
2. Empathy Shifting: Taking the perspective of different stakeholders affected by the issue.
3. Problem Reframing: Viewing the situation from a different angle to uncover hidden opportunities.

Also generate a list of 3-5 relevant tags for the problem space. These should be concise keywords that categorize the domain, technology, or sector involved.

The 'problems' should be a list of compelling issues or challenges identified from the article. Each problem should include:
- A detailed description in the format "There is a need for [something] by [someone] in [context] because [reasons]"
- The specific problem-finding technique used to identify it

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
            
        if not result.get("source_url") and article_data.url:
            print(f"Warning: LLM did not provide 'source_url', falling back to article URL: {article_data.url}")
            result["source_url"] = article_data.url
        
        if "problems" not in result or not isinstance(result.get("problems"), list):
            print(f"Warning: LLM did not provide 'problems' as a list for {article_data.uri}. Setting to empty list.")
            result["problems"] = []
            
        if "tags" not in result or not isinstance(result.get("tags"), list):
            print(f"Warning: LLM did not provide 'tags' as a list for {article_data.uri}. Setting to empty list.")
            result["tags"] = []
            
        return result
    except Exception as e:
        print(f"Error generating problem space for article URI {article_data.uri}: {e}")
        print(traceback.format_exc())
        return {
            "id": article_data.uri or "error", 
            "source_url": article_data.url or "unknown",
            "tags": [],
            "problems": []
        }
