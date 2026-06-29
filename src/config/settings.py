import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", "0.0"))
    
    # Paths
    BASE_DIR: str = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    DATA_DIR: str = os.path.join(BASE_DIR, "data")
    EXECUTIONS_DIR: str = os.path.join(DATA_DIR, "executions")
    REPORTS_DIR: str = os.path.join(BASE_DIR, "reports")
    
    @classmethod
    def initialize_dirs(cls):
        os.makedirs(cls.EXECUTIONS_DIR, exist_ok=True)
        os.makedirs(cls.REPORTS_DIR, exist_ok=True)

settings = Settings()
settings.initialize_dirs()
