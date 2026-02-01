"""Configuration settings for the Research Assistant."""

import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Config:
    """Application configuration."""
    
    # Google AI
    google_api_key: str = os.getenv("GOOGLE_API_KEY", "")
    model_name: str = os.getenv("MODEL_NAME", "gemini-2.0-flash")
    
    # Opik
    opik_api_key: str = os.getenv("OPIK_API_KEY", "")
    opik_workspace: str = os.getenv("OPIK_WORKSPACE", "")
    opik_project_name: str = os.getenv("OPIK_PROJECT_NAME", "research-assistant-adk")
    
    def validate(self) -> bool:
        """Validate that required configuration is present."""
        if not self.google_api_key:
            raise ValueError("GOOGLE_API_KEY is required. Set it in .env file.")
        if not self.opik_api_key:
            raise ValueError("OPIK_API_KEY is required. Set it in .env file.")
        return True


config = Config()
