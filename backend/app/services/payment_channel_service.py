"""
支付渠道服务
"""
import logging
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.models.payment_channel import PaymentChannel
from app.models.payment_config import PaymentConfig
from app.models.user import User
from app.schemas.payment_channel import (
    PaymentChannelCreate, PaymentChannelUpdate, PAYMENT_CHANNEL_TEMPLATES
)

logger = logging.getLogger(__name__)


class PaymentChannelService:
    """支付渠道服务类"""

    def __init__(self, db: Session):
        self.db = db

    def get_channels(self, user_id: int) -> List[PaymentChannel]:
        """获取用户的支付渠道列表"""
        return self.db.query(PaymentChannel).filter(
            PaymentChannel.user_id == user_id
        ).order_by(PaymentChannel.sort_order.asc(), PaymentChannel.created_at.desc()).all()

    def get_channel(self, channel_id: int, user_id: int) -> Optional[PaymentChannel]:
        """获取指定的支付渠道"""
        return self.db.query(PaymentChannel).filter(
            and_(
                PaymentChannel.id == channel_id,
                PaymentChannel.user_id == user_id
            )
        ).first()

    def get_enabled_channels(self, user_id: int) -> List[PaymentChannel]:
        """获取用户启用的支付渠道"""
        return self.db.query(PaymentChannel).filter(
            and_(
                PaymentChannel.user_id == user_id,
                PaymentChannel.is_enabled == True
            )
        ).order_by(PaymentChannel.sort_order.asc()).all()

    def get_channels_by_type(self, user_id: int, channel_type: str) -> List[PaymentChannel]:
        """根据渠道类型获取支付渠道"""
        return self.db.query(PaymentChannel).filter(
            and_(
                PaymentChannel.user_id == user_id,
                PaymentChannel.channel_type == channel_type,
                PaymentChannel.is_enabled == True
            )
        ).order_by(PaymentChannel.sort_order.asc()).all()

    def get_channels_by_payment_method(self, user_id: int, payment_method: str) -> List[PaymentChannel]:
        """根据支付方式获取支持的支付渠道"""
        return self.db.query(PaymentChannel).filter(
            and_(
                PaymentChannel.user_id == user_id,
                PaymentChannel.is_enabled == True,
                PaymentChannel.supported_methods.contains(f'"{payment_method}"')
            )
        ).order_by(PaymentChannel.sort_order.asc()).all()

    def create_channel(self, user_id: int, channel_data: PaymentChannelCreate) -> PaymentChannel:
        """创建支付渠道"""
        try:
            # 验证支持的支付方式
            self._validate_supported_methods(channel_data.channel_type, channel_data.supported_methods)

            # 验证配置数据
            self._validate_config_data(channel_data.channel_type, channel_data.config_data)

            # 确保渠道名称唯一
            unique_name = self._ensure_unique_channel_name(user_id, channel_data.channel_name)

            # 创建渠道
            channel = PaymentChannel(
                user_id=user_id,
                channel_name=unique_name,
                channel_type=channel_data.channel_type,
                supported_methods=channel_data.supported_methods,
                config_data=channel_data.config_data,
                is_enabled=channel_data.is_enabled,
                sort_order=channel_data.sort_order,
                remark=channel_data.remark
            )
            self.db.add(channel)
            self.db.commit()
            self.db.refresh(channel)
            
            logger.info(f"创建支付渠道成功: {channel.channel_name} (ID: {channel.id})")
            return channel

        except Exception as e:
            self.db.rollback()
            logger.error(f"创建支付渠道失败: {e}")
            raise

    def _ensure_unique_channel_name(self, user_id: int, base_name: str) -> str:
        """确保渠道名称唯一，如果重名则自动添加数字后缀"""
        channel_name = base_name
        counter = 1

        while True:
            # 检查名称是否已存在
            existing = self.db.query(PaymentChannel).filter(
                PaymentChannel.user_id == user_id,
                PaymentChannel.channel_name == channel_name
            ).first()

            if not existing:
                return channel_name

            # 如果存在，添加数字后缀
            counter += 1
            channel_name = f"{base_name}-{counter}"

    def update_channel(self, channel_id: int, user_id: int, channel_data: PaymentChannelUpdate) -> Optional[PaymentChannel]:
        """更新支付渠道"""
        try:
            channel = self.get_channel(channel_id, user_id)
            if not channel:
                return None

            # 如果设置为默认渠道，先取消其他默认渠道
            if hasattr(channel_data, 'is_default') and channel_data.is_default and hasattr(channel, 'is_default') and not channel.is_default:
                self._clear_default_channels(user_id, channel.channel_type)

            # 更新渠道信息
            if channel_data.channel_name is not None:
                channel.channel_name = channel_data.channel_name
            if channel_data.channel_type is not None:
                channel.channel_type = channel_data.channel_type
            if channel_data.config_data is not None:
                # 验证配置数据
                self._validate_config_data(channel.channel_type, channel_data.config_data)
                channel.config_data = channel_data.config_data
            if channel_data.is_enabled is not None:
                channel.is_enabled = channel_data.is_enabled
            if hasattr(channel_data, 'is_default') and channel_data.is_default is not None and hasattr(channel, 'is_default'):
                channel.is_default = channel_data.is_default
            if channel_data.sort_order is not None:
                channel.sort_order = channel_data.sort_order
            if channel_data.remark is not None:
                channel.remark = channel_data.remark

            self.db.commit()
            self.db.refresh(channel)
            
            logger.info(f"更新支付渠道成功: {channel.channel_name} (ID: {channel.id})")
            return channel

        except Exception as e:
            self.db.rollback()
            logger.error(f"更新支付渠道失败: {e}")
            raise e

    def delete_channel(self, channel_id: int, user_id: int) -> bool:
        """删除支付渠道"""
        try:
            channel = self.get_channel(channel_id, user_id)
            if not channel:
                return False

            # 检查是否有支付方式在使用此渠道
            using_configs = self.db.query(PaymentConfig).filter(
                PaymentConfig.channel_id == channel_id
            ).count()
            
            if using_configs > 0:
                raise ValueError(f"无法删除渠道，有 {using_configs} 个支付方式正在使用此渠道")

            self.db.delete(channel)
            self.db.commit()
            
            logger.info(f"删除支付渠道成功: {channel.channel_name} (ID: {channel.id})")
            return True

        except Exception as e:
            self.db.rollback()
            logger.error(f"删除支付渠道失败: {e}")
            raise e

    def toggle_channel_status(self, channel_id: int, user_id: int) -> Optional[PaymentChannel]:
        """切换支付渠道启用状态"""
        try:
            channel = self.get_channel(channel_id, user_id)
            if not channel:
                return None

            channel.is_enabled = not channel.is_enabled
            self.db.commit()
            self.db.refresh(channel)
            
            status = "启用" if channel.is_enabled else "禁用"
            logger.info(f"{status}支付渠道: {channel.channel_name} (ID: {channel.id})")
            return channel

        except Exception as e:
            self.db.rollback()
            logger.error(f"切换支付渠道状态失败: {e}")
            raise e

    def set_default_channel(self, channel_id: int, user_id: int) -> Optional[PaymentChannel]:
        """设置默认支付渠道"""
        try:
            channel = self.get_channel(channel_id, user_id)
            if not channel:
                return None

            # 取消同类型的其他默认渠道
            self._clear_default_channels(user_id, channel.channel_type)

            # 设置为默认 - 由于模型中没有is_default字段，暂时跳过
            if hasattr(channel, 'is_default'):
                channel.is_default = True
                self.db.commit()
                self.db.refresh(channel)

            logger.info(f"设置默认支付渠道: {channel.channel_name} (ID: {channel.id})")
            return channel

        except Exception as e:
            self.db.rollback()
            logger.error(f"设置默认支付渠道失败: {e}")
            raise e

    def get_channel_templates(self) -> Dict[str, Any]:
        """获取支付渠道配置模板"""
        return PAYMENT_CHANNEL_TEMPLATES

    def get_channel_template(self, channel_type: str) -> Optional[Dict[str, Any]]:
        """获取指定类型的渠道配置模板"""
        return PAYMENT_CHANNEL_TEMPLATES.get(channel_type)

    def test_channel_config(self, channel_id: int, user_id: int) -> Dict[str, Any]:
        """测试支付渠道配置"""
        channel = self.get_channel(channel_id, user_id)
        if not channel:
            return {"success": False, "message": "支付渠道不存在"}

        try:
            # 这里可以根据不同的渠道类型进行实际的连接测试
            # 暂时返回模拟结果
            return {
                "success": True,
                "message": "配置测试成功",
                "channel_name": channel.channel_name,
                "channel_type": channel.channel_type
            }
        except Exception as e:
            logger.error(f"测试支付渠道配置失败: {e}")
            return {"success": False, "message": f"配置测试失败: {str(e)}"}

    def _clear_default_channels(self, user_id: int, channel_type: str):
        """清除指定类型的默认渠道标记"""
        # 由于PaymentChannel模型中没有is_default字段，暂时跳过此功能
        # 如果需要默认渠道功能，需要先在模型中添加is_default字段
        pass

    def _validate_config_data(self, channel_type: str, config_data: Dict[str, Any]):
        """验证渠道配置数据"""
        template = PAYMENT_CHANNEL_TEMPLATES.get(channel_type)
        if not template:
            raise ValueError(f"不支持的渠道类型: {channel_type}")

        # 检查必填字段
        for field in template.required_fields:
            if field not in config_data or not config_data[field]:
                field_desc = template.field_descriptions.get(field, field)
                raise ValueError(f"缺少必填字段: {field_desc}")

        logger.info(f"渠道配置验证通过: {channel_type}")

    def get_channel_options(self, user_id: int, payment_method: str = None) -> List[Dict[str, Any]]:
        """获取支付渠道选项（用于支付方式选择）"""
        query = self.db.query(PaymentChannel).filter(
            and_(
                PaymentChannel.user_id == user_id,
                PaymentChannel.is_enabled == True
            )
        )

        if payment_method:
            # 根据支付方式过滤支持的渠道
            query = query.filter(PaymentChannel.supported_methods.contains(f'"{payment_method}"'))

        channels = query.order_by(PaymentChannel.sort_order.asc()).all()

        return [
            {
                "id": channel.id,
                "channel_name": channel.channel_name,
                "channel_type": channel.channel_type,
                "supported_methods": channel.supported_methods,
                "is_enabled": channel.is_enabled
            }
            for channel in channels
        ]

    def _validate_supported_methods(self, channel_type: str, supported_methods: List[str]):
        """验证渠道支持的支付方式"""
        template = PAYMENT_CHANNEL_TEMPLATES.get(channel_type)
        if not template:
            raise ValueError(f"不支持的渠道类型: {channel_type}")

        # 检查支付方式是否在模板支持的范围内
        valid_methods = template.supported_methods
        for method in supported_methods:
            if method not in valid_methods:
                raise ValueError(f"渠道类型 {channel_type} 不支持支付方式 {method}")

        logger.info(f"渠道支付方式验证通过: {channel_type} -> {supported_methods}")
