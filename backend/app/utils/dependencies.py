"""
依赖注入工具
"""
from typing import Optional
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User, UserRole, UserStatus
from app.utils.security import verify_token

# HTTP Bearer认证
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """获取当前用户"""
    import logging
    import hashlib
    logger = logging.getLogger(__name__)
    
    try:
        token = credentials.credentials
        # 使用哈希代替明文打印Token
        token_hash = hashlib.sha256(token.encode()).hexdigest()[:8]
        logger.debug(f"收到认证请求 (token_hash: {token_hash})")

        # 验证token
        payload = verify_token(token)
        user_id = payload.get("sub")
        logger.debug(f"Token验证成功，用户ID: {user_id}")

        if user_id is None:
            logger.warning("Token中缺少用户ID")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="无效的访问令牌",
                headers={"WWW-Authenticate": "Bearer"},
            )

        # 查询用户
        user = db.query(User).filter(User.id == user_id).first()
        if user is None:
            logger.warning(f"用户不存在: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户不存在",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.debug(f"用户认证成功: {user.username} (role: {user.role})")
        return user

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Token验证失败: {str(e)}", exc_info=False)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token验证失败",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户"""
    if current_user.status != UserStatus.ACTIVE:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户账户已被禁用"
        )
    return current_user


def require_roles(allowed_roles: list):
    """角色权限装饰器"""
    def role_checker(current_user: User = Depends(get_current_active_user)) -> User:
        if not current_user.has_role(allowed_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="权限不足"
            )
        return current_user
    return role_checker


# 预定义的角色依赖
def get_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """获取管理员用户"""
    if not current_user.has_role(['SUPER_ADMIN', 'ADMIN']):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return current_user


def get_super_admin_user(current_user: User = Depends(get_current_active_user)) -> User:
    """获取超级管理员用户"""
    if not current_user.has_role(['SUPER_ADMIN']):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足"
        )
    return current_user


# 别名函数
require_admin = get_admin_user


# 可选的用户认证（用于公开接口）
async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[User]:
    """获取当前用户（可选）"""
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None
