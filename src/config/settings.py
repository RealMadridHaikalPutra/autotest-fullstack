"""
Configuration and Settings Module
Handles environment variables and application configuration
"""
import os
from typing import Optional
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Settings:
    """Application settings from environment variables"""
    
    # Google Cloud Platform
    GCP_PROJECT_ID: str = os.getenv("GCP_PROJECT_ID", "")
    GCP_LOCATION: str = os.getenv("GCP_LOCATION", "us-central1")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-1.5-pro")
    GOOGLE_API_KEY: Optional[str] = os.getenv("GOOGLE_API_KEY")
    
    # API Configuration
    API_BASE_URL: str = os.getenv("API_BASE_URL", "https://mirorim.ddns.net:6789/backendbandung/dynamicConfigure")
    
    # Application
    OUTPUT_FORMAT: str = os.getenv("OUTPUT_FORMAT", "json")
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    
    # Paths
    BASE_DIR: Path = Path(__file__).parent.parent.parent
    OUTPUT_DIR: Path = BASE_DIR / "output"
    EXAMPLES_DIR: Path = BASE_DIR / "examples"
    
    # Gemini Configuration
    GEMINI_TEMPERATURE: float = 0.7
    GEMINI_MAX_OUTPUT_TOKENS: int = 16384  # Increased for more test scenarios
    GEMINI_TOP_P: float = 0.95
    GEMINI_TOP_K: int = 40
    
    @classmethod
    def validate(cls) -> bool:
        """Validate required settings"""
        if not cls.GCP_PROJECT_ID:
            raise ValueError("GCP_PROJECT_ID is required in .env file")
        return True
    
    @classmethod
    def ensure_output_dir(cls) -> None:
        """Ensure output directory exists"""
        cls.OUTPUT_DIR.mkdir(exist_ok=True, parents=True)


# Global settings instance
settings = Settings()
