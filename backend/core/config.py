from pydantic_settings import SettingsConfigDict, BaseSettings


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file='.env', extra='ignore')
    secret_key: str
    algorithm: str = 'HS256'
    access_token_expire_minutes: int = 60 * 24
    refresh_token_expire_days: int = 7
    database_url: str
    debug: bool


settings = Settings()
