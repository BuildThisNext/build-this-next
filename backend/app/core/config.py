from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    EVENT_REGISTRY_API_KEY: str
    VERTEX_PROJECT_ID: str
    VERTEX_LOCATION: str
    VERTEX_MODEL_ID: str
    
    # Firestore settings
    FIRESTORE_ARTICLE_REDUCTION_BATCH_SIZE: int = 5
    
    class Config:
        env_file = ".env"

settings = Settings()
