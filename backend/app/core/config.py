from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Course Companion FTE API"
    app_env: str = "development"
    app_debug: bool = True

    mysql_dsn: str = "mysql+pymysql://root:password@localhost:3306/course_companion"
    sql_echo: bool = False

    default_quiz_limit: int = 10
    max_quiz_limit: int = 50

    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    access_token_exp_minutes: int = 30
    refresh_token_exp_days: int = 14
    default_plan_code: str = "free"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
