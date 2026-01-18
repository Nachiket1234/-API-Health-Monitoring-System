from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    aws_region: str = "us-east-1"
    aws_access_key_id: str = ""
    aws_secret_access_key: str = ""
    ses_from_email: str
    check_interval_seconds: int = 60
    
    class Config:
        env_file = ".env"

settings = Settings()
