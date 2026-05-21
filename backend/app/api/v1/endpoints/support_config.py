"""
售后服务配置API端点
"""
from typing import Any, Dict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import User
from app.utils.dependencies import get_admin_user, get_current_user
from app.models.support_config import SupportConfig
from app.schemas.support_config import SupportConfigCreate, SupportConfigResponse, QQServiceConfig, WechatServiceConfig, ServiceTermsConfig, NoticeConfig

admin_router = APIRouter()
public_router = APIRouter()


@admin_router.get("", response_model=SupportConfigResponse)
def get_support_config(
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取售后服务配置"""
    
    # 查询当前用户的配置
    config = db.query(SupportConfig).filter(
        SupportConfig.user_id == current_user.id
    ).first()
    
    if not config:
        # 如果没有配置，返回默认配置
        return SupportConfigResponse(
            qq_service=QQServiceConfig(),
            wechat_service=WechatServiceConfig(),
            service_terms=ServiceTermsConfig(),
            notice_config=NoticeConfig()
        )

    return SupportConfigResponse.from_db_model(config)


@admin_router.post("", response_model=SupportConfigResponse)
def save_support_config(
    config_data: SupportConfigCreate,
    current_user: User = Depends(get_admin_user),
    db: Session = Depends(get_db)
) -> Any:
    """保存售后服务配置"""
    
    # 查询是否已有配置
    existing_config = db.query(SupportConfig).filter(
        SupportConfig.user_id == current_user.id
    ).first()
    
    if existing_config:
        # 更新现有配置
        existing_config.qq_service = config_data.qq_service.dict()
        existing_config.wechat_service = config_data.wechat_service.dict()
        existing_config.service_terms = config_data.service_terms.dict()
        existing_config.notice_config = config_data.notice_config.dict()
        config = existing_config
    else:
        # 创建新配置
        config = SupportConfig(
            user_id=current_user.id,
            qq_service=config_data.qq_service.dict(),
            wechat_service=config_data.wechat_service.dict(),
            service_terms=config_data.service_terms.dict(),
            notice_config=config_data.notice_config.dict()
        )
        db.add(config)
    
    db.commit()
    db.refresh(config)

    return SupportConfigResponse.from_db_model(config)


@public_router.get("/public", response_model=SupportConfigResponse)
def get_public_support_config(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """获取公开的售后服务配置（普通用户可访问）"""

    from app.models.user import UserRole

    print(f"🔍 当前用户: {current_user.username} (ID: {current_user.id})")
    print(f"🔍 当前用户的parent_admin_id: {current_user.parent_admin_id}")

    # 如果当前用户有parent_admin_id，查询对应管理员的配置
    if current_user.parent_admin_id:
        admin_id = current_user.parent_admin_id

        config = db.query(SupportConfig).filter(
            SupportConfig.user_id == admin_id
        ).first()

        if config:
            result = SupportConfigResponse.from_db_model(config)
            return result

    # 如果当前用户没有parent_admin_id，或者没有找到配置，查询第一个管理员的配置
    config = db.query(SupportConfig).join(User).filter(
        User.role.in_([UserRole.ADMIN, UserRole.SUPER_ADMIN])
    ).first()

    if config:
        result = SupportConfigResponse.from_db_model(config)
        return result

    # 如果没有任何配置，返回默认配置
    return SupportConfigResponse(
        qq_service=QQServiceConfig(),
        wechat_service=WechatServiceConfig(),
        service_terms=ServiceTermsConfig(),
        notice_config=NoticeConfig()
    )
