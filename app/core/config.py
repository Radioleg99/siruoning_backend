from typing import List, Union
from pydantic import AnyHttpUrl, validator
from pydantic_settings import BaseSettings
import os

class Settings(BaseSettings):
    PROJECT_NAME: str = "思若宁后端"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # 数据库配置 - Supabase
    POSTGRES_SERVER: str = "aws-1-eu-north-1.pooler.supabase.com"
    POSTGRES_USER: str = "postgres.gtctcqacuhjbnpgmbosk"
    SUPABASE_PASSWORD: str = "derzauberberg125"
    POSTGRES_DB: str = "postgres"
    POSTGRES_PORT: str = "6543"
    
    @property
    def POSTGRES_PASSWORD(self) -> str:
        return self.SUPABASE_PASSWORD
    
    # Docker Compose配置（可选）
    COMPOSE_PROJECT_NAME: str = "siruoning-backend"
    
    # 数据库URL
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> str:
        import urllib.parse
        encoded_password = urllib.parse.quote_plus(self.POSTGRES_PASSWORD)
        return f"postgresql://{self.POSTGRES_USER}:{encoded_password}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    
    # CORS配置
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []
    
    @validator("BACKEND_CORS_ORIGINS", pre=True)
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> Union[List[str], str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)
    
    # JWT配置
    SECRET_KEY: str = "your-secret-key-here"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings() 