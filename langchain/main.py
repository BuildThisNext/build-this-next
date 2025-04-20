from fastapi import FastAPI, Body # Import Body
from schemas import NewsArticleInput, ProblemSpace
from langchain_logic import generate_problem_space_from_news, run_chain # Import necessary functions and models
from pydantic import BaseModel # Import BaseModel for the simple text input

# Define a simple model for the basic text endpoint
class TextInput(BaseModel):
    text: str

app = FastAPI(
    title="Build-This-Next LangChain Service",
    description="Provides endpoints for generating project ideas from news articles.",
)

@app.post("/generate-problem-space", response_model=ProblemSpace)
async def generate_problem_space_endpoint(article: NewsArticleInput = Body(...)): # Explicitly define article as coming from the Body
    """
    Receives news article data (from request body) and returns a generated problem space idea.
    """
    result = generate_problem_space_from_news(article)
    return result

# Optional: Keep the old endpoint if still needed, but ensure it uses the TextInput model
@app.post("/process-text", response_model=str)
async def process_text_endpoint(input_data: TextInput):
    """
    Basic endpoint to process text using the simple chain.
    Expects JSON: {"text": "your input text"}
    """
    result = run_chain(input_data.text)
    return result

@app.get("/")
async def read_root():
    return {"message": "Welcome to the Build-This-Next LangChain Service"}

# Add other endpoints as needed

