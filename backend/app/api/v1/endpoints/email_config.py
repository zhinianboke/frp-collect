"""
邮箱配置管理API端点（超级管理员专用）
"""
from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from datetime import datetime

from app.core.database import get_db
from app.models import User, EmailConfig
from app.schemas.email_config import (
    EmailConfigCreate, EmailConfigUpdate, EmailConfigResponse,
    EmailConfigDetail, EmailTestRequest, EmailTestResponse,
    EmailConfigListQuery, EmailConfigListResponse, SetDefaultConfigRequest
)
from app.utils.dependencies import get_current_active_user
from app.services.email_service import create_email_service_with_config, reload_email_service, get_smtp_config_suggestions

router = APIRouter()


def check_super_admin_permission(current_user: User):
    """检查超级管理员权限"""
    if current_user.role.value != 'SUPER_ADMIN':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="权限不足，只有超级管理员可以管理邮箱配置"
        )


@router.get("/", response_model=EmailConfigListResponse)
def get_email_configs(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    config_name: str = Query(None),
    smtp_host: str = Query(None),
    is_active: bool = Query(None),
    is_default: bool = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取邮箱配置列表"""
    check_super_admin_permission(current_user)
    
    query = db.query(EmailConfig)
    
    # 应用筛选条件
    if config_name:
        query = query.filter(EmailConfig.config_name.contains(config_name))
    if smtp_host:
        query = query.filter(EmailConfig.smtp_host.contains(smtp_host))
    if is_active is not None:
        query = query.filter(EmailConfig.is_active == is_active)
    if is_default is not None:
        query = query.filter(EmailConfig.is_default == is_default)
    
    # 计算总数
    total = query.count()
    
    # 分页查询
    configs = query.offset((page - 1) * page_size).limit(page_size).all()
    
    return EmailConfigListResponse(
        items=[EmailConfigResponse.model_validate(config) for config in configs],
        total=total,
        page=page,
        page_size=page_size,
        total_pages=(total + page_size - 1) // page_size
    )


@router.post("/", response_model=EmailConfigResponse)
def create_email_config(
    config_data: EmailConfigCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """创建邮箱配置"""
    check_super_admin_permission(current_user)
    
    # 检查配置名称是否已存在
    if config_data.config_name:
        existing_config = db.query(EmailConfig).filter(
            EmailConfig.config_name == config_data.config_name
        ).first()
        if existing_config:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="配置名称已存在"
            )
    
    # 如果设置为默认配置，先取消其他默认配置
    if config_data.is_default:
        db.query(EmailConfig).filter(EmailConfig.is_default == True).update(
            {"is_default": False}
        )
    
    # 创建新配置
    email_config = EmailConfig(**config_data.model_dump())
    db.add(email_config)
    db.commit()
    db.refresh(email_config)
    
    return EmailConfigResponse.model_validate(email_config)


@router.get("/{config_id}", response_model=EmailConfigDetail)
def get_email_config(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """获取邮箱配置详情"""
    check_super_admin_permission(current_user)
    
    config = db.query(EmailConfig).filter(EmailConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邮箱配置不存在"
        )
    
    return EmailConfigDetail.model_validate(config)


@router.put("/{config_id}", response_model=EmailConfigResponse)
def update_email_config(
    config_id: int,
    config_data: EmailConfigUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """更新邮箱配置"""
    check_super_admin_permission(current_user)
    
    config = db.query(EmailConfig).filter(EmailConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邮箱配置不存在"
        )
    
    # 检查配置名称是否已存在（排除当前配置）
    if config_data.config_name:
        existing_config = db.query(EmailConfig).filter(
            EmailConfig.config_name == config_data.config_name,
            EmailConfig.id != config_id
        ).first()
        if existing_config:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="配置名称已存在"
            )
    
    # 如果设置为默认配置，先取消其他默认配置
    if config_data.is_default:
        db.query(EmailConfig).filter(
            EmailConfig.is_default == True,
            EmailConfig.id != config_id
        ).update({"is_default": False})
    
    # 更新配置
    update_data = config_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(config, field, value)

    db.commit()
    db.refresh(config)

    # 如果更新的是默认配置，重新加载邮件服务
    if config.is_default:
        reload_email_service()

    return EmailConfigResponse.model_validate(config)


@router.delete("/{config_id}")
def delete_email_config(
    config_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """删除邮箱配置"""
    check_super_admin_permission(current_user)
    
    config = db.query(EmailConfig).filter(EmailConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邮箱配置不存在"
        )
    
    # 如果是默认配置，不允许删除
    if config.is_default:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除默认邮箱配置"
        )
    
    db.delete(config)
    db.commit()
    
    return {"message": "邮箱配置删除成功"}


@router.post("/{config_id}/test", response_model=EmailTestResponse)
def test_email_config(
    config_id: int,
    test_data: EmailTestRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """测试邮箱配置"""
    check_super_admin_permission(current_user)
    
    config = db.query(EmailConfig).filter(EmailConfig.id == config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邮箱配置不存在"
        )
    
    try:
        # 使用指定配置创建邮件服务实例
        email_service = create_email_service_with_config(config)

        # 先测试连接
        connection_test = email_service.test_connection()
        if not connection_test["success"]:
            # 连接测试失败
            test_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            config.last_test_at = test_time
            config.test_status = "failed"
            config.test_message = f"连接测试失败: {connection_test['message']}"
            db.commit()

            return EmailTestResponse(
                success=False,
                message=config.test_message,
                test_time=test_time
            )

        # 发送测试邮件
        success = email_service.send_email(
            [test_data.test_email],
            test_data.test_subject,
            test_data.test_content,
            "html"
        )

        # 更新测试状态
        test_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        config.last_test_at = test_time
        config.test_status = "success" if success else "failed"
        config.test_message = "测试邮件发送成功" if success else "测试邮件发送失败"

        db.commit()

        return EmailTestResponse(
            success=success,
            message=config.test_message,
            test_time=test_time
        )
        
    except Exception as e:
        # 更新测试状态
        test_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        config.last_test_at = test_time
        config.test_status = "failed"
        config.test_message = f"测试失败: {str(e)}"
        
        db.commit()
        
        return EmailTestResponse(
            success=False,
            message=config.test_message,
            test_time=test_time
        )


@router.post("/set-default", response_model=dict)
def set_default_config(
    request_data: SetDefaultConfigRequest,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """设置默认邮箱配置"""
    check_super_admin_permission(current_user)
    
    config = db.query(EmailConfig).filter(EmailConfig.id == request_data.config_id).first()
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="邮箱配置不存在"
        )
    
    # 取消所有默认配置
    db.query(EmailConfig).filter(EmailConfig.is_default == True).update(
        {"is_default": False}
    )
    
    # 设置新的默认配置
    config.is_default = True
    db.commit()

    # 重新加载邮件服务以使用新的默认配置
    reload_email_service()

    return {"message": "默认邮箱配置设置成功"}


@router.get("/smtp-suggestions/{email}")
def get_smtp_suggestions(
    email: str,
    current_user: User = Depends(get_current_active_user)
) -> Any:
    """根据邮箱地址获取SMTP配置建议"""
    check_super_admin_permission(current_user)

    # 提取邮箱域名
    if '@' not in email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的邮箱地址"
        )

    domain = email.split('@')[1]
    suggestions = get_smtp_config_suggestions(domain)

    return {
        "email": email,
        "domain": domain,
        "suggestions": suggestions
    }
