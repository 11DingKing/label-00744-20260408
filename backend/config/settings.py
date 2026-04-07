"""应用配置

安全说明：
- MYSQL_PASSWORD：默认为空，必须通过环境变量注入（docker-compose.yml 已配置）
- JWT_SECRET：默认为空，支持自动生成随机密钥（每次重启会变化，生产环境应固定配置）
- LLM_API_KEY：可选，配置后使用外部大模型增强生成效果
"""
import secrets
from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    # 数据库（密码通过环境变量注入，见 docker-compose.yml）
    MYSQL_HOST: str = "mysql"
    MYSQL_PORT: int = 3306
    MYSQL_USER: str = "root"
    MYSQL_PASSWORD: str = ""
    MYSQL_DB: str = "buddha_agent"

    # Redis
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0

    # JWT（密钥通过环境变量注入；支持自动生成随机密钥）
    JWT_SECRET: str = ""
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 1440

    # LLM
    LLM_API_KEY: str = ""
    LLM_BASE_URL: str = "https://api.openai.com/v1"
    LLM_MODEL: str = "gpt-4o-mini"

    # 上传
    UPLOAD_DIR: str = "./uploads"

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"mysql+aiomysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
            "?charset=utf8mb4"
        )

    @property
    def SYNC_DATABASE_URL(self) -> str:
        return (
            f"mysql+pymysql://{self.MYSQL_USER}:{self.MYSQL_PASSWORD}"
            f"@{self.MYSQL_HOST}:{self.MYSQL_PORT}/{self.MYSQL_DB}"
            "?charset=utf8mb4"
        )

    @property
    def REDIS_URL(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    model_config = ConfigDict(env_file=".env")


settings = Settings()

# 如果 JWT_SECRET 未通过环境变量配置，自动生成随机密钥
if not settings.JWT_SECRET:
    settings.JWT_SECRET = secrets.token_urlsafe(32)
