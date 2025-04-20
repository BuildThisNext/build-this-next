from fastapi import FastAPI
from pydantic import BaseModel
# Import the LangChain logic function
from langchain_logic import run_chain

app = FastAPI()

# Optional: Define a request body model if you expect data
class ProcessRequest(BaseModel):
    text: str

# Optional: Define a response body model
class ProcessResponse(BaseModel):
    status: str
    result: str

@app.post("/api/process", response_model=ProcessResponse)
async def process_endpoint(request: ProcessRequest):
    """
    Processes the incoming request using LangChain logic.
    """
    print(f"Received text: {request.text}")
    # Call the LangChain logic function
    processed_result = run_chain(request.text)
    return {"status": "success", "result": processed_result}

# Add a root endpoint for basic checks
@app.get("/")
async def root():
    return {"message": "FastAPI server is running"}

