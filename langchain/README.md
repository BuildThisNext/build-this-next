# LangChain Service for Build-This-Next

This directory contains the Python code for the LangChain service used by the Build-This-Next application. It uses FastAPI to expose endpoints and LangChain with OpenAI models to process data.

## Project Structure

```plaintext
langchain/
├── main.py                  # FastAPI application and endpoints
├── schemas.py               # Pydantic models for request/response schemas
├── chains/                  # LangChain chains and prompts
│   ├── __init__.py
│   └── problem_space.py     # Problem space generation chain
├── services/                # External service integrations
│   ├── __init__.py
│   └── firestore.py         # Firestore database operations
├── scheduler.py             # Periodic job execution logic
└── requirements.txt         # Project dependencies
```

## Core Functionality

The primary function currently implemented is `generate_problem_space_from_news`. This function takes data representing a news article and uses an LLM agent to generate a potential "Problem Space" - a software project idea inspired by the article's content. Each problem is identified using specific problem-finding techniques (Challenging Assumptions, Empathy Shifting, or Problem Reframing) and the problem space includes relevant tags.

## API Endpoints

- **POST `/generate-problem-space`**: Accepts a JSON payload conforming to the `NewsArticleInput` schema and returns a generated `ProblemSpace` object.
- **POST `/process-text`**: Accepts a simple JSON payload `{"text": "your input"}` and returns a string result from the basic chain.
- **GET `/`**: Returns a welcome message.

## Request Formats

### Generate Problem Space from News

The endpoint responsible for generating problem spaces expects a JSON payload conforming to the `NewsArticleInput` schema defined in `schemas.py`.

**Schema Overview:**

- `uri`: (string, required) - Unique identifier for the news article.
- `url`: (string, optional) - URL of the news article.
- `title`: (string, required) - Title of the news article.
- `body`: (string, required) - Main content/body of the news article.
- `source`: (object, optional) - Information about the news source.
  - `uri`: (string, optional)
  - `dataType`: (string, optional)
  - `title`: (string, optional) - Title of the source publication.
- `date`: (string, optional) - Publication date (e.g., "YYYY-MM-DD").
- `time`: (string, optional) - Publication time.
- `sentiment`: (float, optional) - Sentiment score.

**Example Request Body (JSON):**

```json
{
  "uri": "news123",
  "url": "http://example.com/news/ai-weather-prediction",
  "title": "Groundbreaking Study Shows AI Can Predict Weather Patterns with Unprecedented Accuracy",
  "body": "Researchers have developed a new AI model that analyzes vast amounts of satellite data to forecast weather phenomena weeks in advance. This could revolutionize agriculture, disaster preparedness, and transportation logistics. The model identifies subtle correlations previously missed by traditional methods.",
  "source": {
    "uri": "src456",
    "dataType": "news",
    "title": "Tech Chronicle"
  },
  "date": "2023-10-27",
  "time": "09:00:00",
  "sentiment": 0.8
}
```

## Response Format

The generated problem space follows this structure:

```json
{
  "id": "unique-identifier",
  "source_url": "https://example.com/article",
  "problems": [
    "Problem statement 1 identified from the article",
    "Problem statement 2 identified from the article",
    "..."
  ]
}
```

## Setup and Running

1. Ensure you have Python 3.10+ installed.
2. Create a virtual environment: `python -m venv venv`
3. Activate the environment:
   - macOS/Linux: `source venv/bin/activate`
   - Windows: `venv\Scripts\activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Create a `.env` file in this directory and add your `OPENAI_API_KEY`.

   ```dotenv
   OPENAI_API_KEY="your-api-key-here"
   ```

6. Run the FastAPI server: `uvicorn main:app --reload --port 8000` (Adjust port if needed)

Now you can send POST requests to `http://localhost:8000/generate-problem-space`.
