"""
安全相关工具函数
"""
from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
import secrets
import string
import re
import uuid

from app.core.config import settings

# 密码加密上下文
import logging
logger = logging.getLogger(__name__)

try:
    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    logger.info("✅ bcrypt密码加密初始化成功")
except Exception as e:
    # bcrypt初始化失败，系统无法启动
    logger.critical(f"❌ bcrypt初始化失败: {e}")
    logger.critical("系统无法启动，请安装bcrypt: pip install bcrypt")
    logger.critical("如果bcrypt已安装，请检查Python版本兼容性")
    raise SystemExit(1)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> dict:
    """验证令牌"""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效的访问令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )


def get_password_hash(password: str) -> str:
    """获取密码哈希"""
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def generate_random_string(length: int = 32) -> str:
    """生成随机字符串"""
    alphabet = string.ascii_letters + string.digits
    return ''.join(secrets.choice(alphabet) for _ in range(length))


def generate_order_no() -> str:
    """生成订单号"""
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_str = generate_random_string(6)
    return f"FRP{timestamp}{random_str}"


def generate_user_token() -> str:
    """生成16位UUID用户Token"""
    # 生成UUID4并取前16位
    return str(uuid.uuid4()).replace('-', '')[:16]


def generate_invite_code() -> str:
    """生成16位UUID邀请码"""
    # 生成UUID4并取前16位
    return str(uuid.uuid4()).replace('-', '')[:16]


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_username(username: str) -> bool:
    """验证用户名格式"""
    import re
    # 用户名只能包含字母、数字、下划线，长度3-20
    pattern = r'^[a-zA-Z0-9_]{3,20}$'
    return re.match(pattern, username) is not None


def validate_password(password: str) -> bool:
    """验证密码强度"""
    # 密码至少8位，包含字母和数字
    if len(password) < 8:
        return False
    
    has_letter = any(c.isalpha() for c in password)
    has_digit = any(c.isdigit() for c in password)
    
    return has_letter and has_digit


def mask_sensitive_data(data: str, mask_char: str = "*", visible_chars: int = 4) -> str:
    """掩码敏感数据"""
    if not data or len(data) <= visible_chars:
        return data
    
    visible_part = data[:visible_chars]
    masked_part = mask_char * (len(data) - visible_chars)
    return visible_part + masked_part
