from fastapi import FastAPI, Body
from pydantic import BaseModel
from schemas import NewsArticleInput, ProblemSpace
from chains.problem_space import generate_problem_space_from_news, run_chain
from services.firestore import init_firestore

# Initialize services
init_firestore()

# Define a simple model for the basic text endpoint
class TextInput(BaseModel):
    text: str

app = FastAPI(
    title="Build-This-Next LangChain Service",
    description="Provides endpoints for generating project ideas from news articles.",
)

@app.post("/generate-problem-space", response_model=ProblemSpace)
async def generate_problem_space_endpoint(article: NewsArticleInput = Body(...)):
    """
    Receives news article data (from request body) and returns a generated problem space idea.
    """
    result = generate_problem_space_from_news(article)
    return result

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

