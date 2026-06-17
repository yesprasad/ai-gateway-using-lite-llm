from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    model_alias: str
    litellm_proxy_base:str
    app_name:str

    class Config:
        env_file:str = ".env"

settings = Settings()

