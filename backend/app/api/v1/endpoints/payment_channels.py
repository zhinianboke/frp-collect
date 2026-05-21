"""
支付渠道API端点
"""
import logging
from typing import List, Any
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.core.database import get_db
from app.utils.dependencies import get_current_active_user
from app.models.user import User
from app.services.payment_channel_service import PaymentChannelService
from app.schemas.payment_channel import (
    PaymentChannelCreate, PaymentChannelUpdate, PaymentChannelResponse,
    PaymentChannelListResponse, PaymentChannelOption, PaymentChannelTestRequest
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/channels", response_model=PaymentChannelListResponse)
def get_payment_channels(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取支付渠道列表
    """
    try:
        # 只有管理员可以访问
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以管理支付渠道"
            )

        service = PaymentChannelService(db)
        channels = service.get_channels(current_user.id)

        return PaymentChannelListResponse(
            channels=[PaymentChannelResponse.from_orm(c) for c in channels],
            total=len(channels)
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取支付渠道列表失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取支付渠道列表失败"
        )


@router.get("/channels/{channel_id}", response_model=PaymentChannelResponse)
def get_payment_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取指定的支付渠道
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以访问支付渠道"
            )

        service = PaymentChannelService(db)
        channel = service.get_channel(channel_id, current_user.id)

        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="支付渠道不存在"
            )

        return PaymentChannelResponse.from_orm(channel)

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取支付渠道失败"
        )


@router.post("/channels", response_model=PaymentChannelResponse)
def create_payment_channel(
    channel_data: PaymentChannelCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    创建支付渠道
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以创建支付渠道"
            )

        service = PaymentChannelService(db)
        channel = service.create_channel(current_user.id, channel_data)

        return PaymentChannelResponse.from_orm(channel)

    except IntegrityError as e:
        logger.error(f"数据库完整性错误: {e}")

        # 处理数据库完整性错误
        if "Duplicate entry" in str(e) and "unique_user_channel_name" in str(e):
            return {
                "success": False,
                "message": "渠道名称已存在，请使用不同的名称"
            }

        return {
            "success": False,
            "message": "数据完整性错误"
        }
    except ValueError as e:
        return {
            "success": False,
            "message": str(e)
        }
    except Exception as e:
        logger.error(f"创建支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="创建支付渠道失败"
        )


@router.put("/channels/{channel_id}", response_model=PaymentChannelResponse)
def update_payment_channel(
    channel_id: int,
    channel_data: PaymentChannelUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    更新支付渠道
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以更新支付渠道"
            )

        service = PaymentChannelService(db)
        channel = service.update_channel(channel_id, current_user.id, channel_data)

        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="支付渠道不存在"
            )

        return PaymentChannelResponse.from_orm(channel)

    except IntegrityError as e:
        logger.error(f"数据库完整性错误: {e}")

        # 处理数据库完整性错误
        if "Duplicate entry" in str(e) and "unique_user_channel_name" in str(e):
            return {
                "success": False,
                "message": "渠道名称已存在，请使用不同的名称"
            }

        return {
            "success": False,
            "message": "数据完整性错误"
        }
    except ValueError as e:
        return {
            "success": False,
            "message": str(e)
        }
    except Exception as e:
        logger.error(f"更新支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="更新支付渠道失败"
        )


@router.delete("/channels/{channel_id}")
def delete_payment_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    删除支付渠道
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以删除支付渠道"
            )

        service = PaymentChannelService(db)
        success = service.delete_channel(channel_id, current_user.id)

        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="支付渠道不存在"
            )

        return {"success": True, "message": "支付渠道删除成功"}

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"删除支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="删除支付渠道失败"
        )


@router.post("/channels/{channel_id}/toggle")
def toggle_payment_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    切换支付渠道启用状态
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以切换支付渠道状态"
            )

        service = PaymentChannelService(db)
        channel = service.toggle_channel_status(channel_id, current_user.id)

        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="支付渠道不存在"
            )

        status_text = "启用" if channel.is_enabled else "禁用"
        return {"success": True, "message": f"支付渠道已{status_text}"}

    except Exception as e:
        logger.error(f"切换支付渠道状态失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="切换支付渠道状态失败"
        )


@router.post("/channels/{channel_id}/set-default")
def set_default_payment_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    设置默认支付渠道
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以设置默认支付渠道"
            )

        service = PaymentChannelService(db)
        channel = service.set_default_channel(channel_id, current_user.id)

        if not channel:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="支付渠道不存在"
            )

        return {"success": True, "message": "默认支付渠道设置成功"}

    except Exception as e:
        logger.error(f"设置默认支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="设置默认支付渠道失败"
        )


@router.get("/channel-templates")
def get_channel_templates(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取支付渠道配置模板
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以访问渠道模板"
            )

        service = PaymentChannelService(db)
        templates = service.get_channel_templates()

        return {"success": True, "data": templates}

    except Exception as e:
        logger.error(f"获取渠道模板失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取渠道模板失败"
        )


@router.get("/channel-options")
def get_channel_options(
    payment_method: str = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    获取支付渠道选项（用于支付方式选择）
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以访问渠道选项"
            )

        service = PaymentChannelService(db)
        options = service.get_channel_options(current_user.id, payment_method)

        return {"success": True, "data": options}

    except Exception as e:
        logger.error(f"获取渠道选项失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取渠道选项失败"
        )


@router.post("/channels/{channel_id}/test")
def test_payment_channel(
    channel_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Any:
    """
    测试支付渠道配置
    """
    try:
        if not current_user.has_role(['ADMIN', 'SUPER_ADMIN']):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="只有管理员可以测试支付渠道"
            )

        service = PaymentChannelService(db)
        result = service.test_channel_config(channel_id, current_user.id)

        return result

    except Exception as e:
        logger.error(f"测试支付渠道失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="测试支付渠道失败"
        )
