from pydantic import BaseModel

class NewsPullResponseSchema(BaseModel):
    success: bool
    message: str  
