"""
应用配置模块
"""
import os
import sys
from typing import List, Optional

try:
    from pydantic_settings import BaseSettings
    from pydantic import field_validator
except ImportError:
    from pydantic import BaseSettings, validator as field_validator


class Settings(BaseSettings):
    """应用配置类"""

    # 项目基础配置
    PROJECT_NAME: str = "FRP代理服务管理系统"
    SECRET_KEY: str = "your-secret-key-change-in-production-at-least-32-chars"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    API_V1_STR: str = "/api/v1"
    
    @field_validator('SECRET_KEY')
    @classmethod
    def validate_secret_key(cls, v, info=None):
        """验证SECRET_KEY强度"""
        # 检查是否使用默认值
        if v == "your-secret-key-here":
            if os.getenv('ENVIRONMENT') == 'production':
                print("❌ 生产环境不能使用默认SECRET_KEY")
                print("请设置环境变量: SECRET_KEY=<your-strong-secret-key>")
                sys.exit(1)
            else:
                print("⚠️ 警告: 使用默认SECRET_KEY，请在生产环境前修改")
        
        # 检查密钥长度
        if len(v) < 32:
            print(f"⚠️ SECRET_KEY长度不足（当前:{len(v)}，建议:≥32）")
            if os.getenv('ENVIRONMENT') == 'production':
                print("❌ 生产环境SECRET_KEY长度必须至少32个字符")
                sys.exit(1)
        
        return v

    # 数据库配置
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_NAME: str = "frp_collect"
    DB_USER: str = "frpuser"
    DB_PASSWORD: str = "frppassword"

    @property
    def DATABASE_URL(self) -> str:
        """数据库连接URL"""
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    # Redis配置
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    @property
    def REDIS_URL(self) -> str:
        """Redis连接URL"""
        if self.REDIS_PASSWORD:
            return f"redis://:{self.REDIS_PASSWORD}@{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

    # JWT配置
    JWT_SECRET: str = "your-jwt-secret-key"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080  # 7天
    
    @field_validator('JWT_SECRET')
    @classmethod
    def validate_jwt_secret(cls, v, info=None):
        """验证JWT_SECRET强度"""
        # 检查是否使用默认值
        if v == "your-jwt-secret-key":
            if os.getenv('ENVIRONMENT') == 'production':
                print("❌ 生产环境不能使用默认JWT_SECRET")
                print("请设置环境变量: JWT_SECRET=<your-strong-jwt-secret>")
                sys.exit(1)
            else:
                print("⚠️ 警告: 使用默认JWT_SECRET，请在生产环境前修改")
        
        # 检查密钥长度
        if len(v) < 32:
            print(f"⚠️ JWT_SECRET长度不足（当前:{len(v)}，建议:≥32）")
            if os.getenv('ENVIRONMENT') == 'production':
                print("❌ 生产环境JWT_SECRET长度必须至少32个字符")
                sys.exit(1)
        
        return v

    # CORS配置
    BACKEND_CORS_ORIGINS: str = "http://localhost:3024,http://127.0.0.1:3024,http://localhost:3023,http://127.0.0.1:3023,http://localhost:3000,http://127.0.0.1:3000,http://localhost:8080,http://127.0.0.1:8080,http://localhost:8043,http://127.0.0.1:8043"

    @property
    def CORS_ORIGINS(self):
        """获取CORS配置列表"""
        cors_origins = os.getenv("BACKEND_CORS_ORIGINS", self.BACKEND_CORS_ORIGINS)
        if isinstance(cors_origins, str):
            return [origin.strip() for origin in cors_origins.split(",") if origin.strip()]
        return cors_origins

    # 邮件配置已移至数据库管理，不再使用环境变量

    # 服务端口配置
    BACKEND_PORT: int = 8000



    # 文件上传配置
    UPLOAD_PATH: str = "./uploads"
    MAX_FILE_SIZE: int = 10485760  # 10MB

    # 日志配置
    LOG_LEVEL: str = "DEBUG"  # 设置为DEBUG以查看详细日志
    LOG_FILE: str = "./logs/app.log"

    class Config:
        env_file = [".env", "../.env", "../../.env"]  # 支持多个路径
        case_sensitive = True
        extra = "ignore"  # 忽略额外的环境变量


# 创建配置实例
settings = Settings()
