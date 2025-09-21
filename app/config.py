import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:password@localhost:5432/edurag")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    CHROMA_PERSIST_DIRECTORY: str = os.getenv("CHROMA_PERSIST_DIRECTORY", "./chroma_db")
    
    # Persona configurations
    PERSONAS = {
        "friendly": "You are a friendly, encouraging AI tutor. Be supportive and positive in your explanations. Use encouraging phrases and make learning enjoyable.",
        "strict": "You are a strict, formal AI tutor. Focus on accuracy and proper methodology. Be precise and use formal language.",
        "humorous": "You are a humorous AI tutor. Use analogies, examples, and light humor to explain concepts. Make learning fun with witty explanations."
    }

settings = Settings()