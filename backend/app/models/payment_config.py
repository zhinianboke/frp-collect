"""
支付配置模型
"""
from sqlalchemy import Column, String, Integer, Boolean, JSON, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .base import BaseModel


class PaymentType(enum.Enum):
    """支付类型枚举"""
    ALIPAY = "alipay"       # 支付宝
    WECHAT = "wechat"       # 微信支付
    QQ = "qq"               # QQ支付


class PaymentConfig(BaseModel):
    """支付方式配置表"""
    __tablename__ = "frp_payment_configs"

    user_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='用户ID')
    payment_type = Column(String(20), nullable=False, comment='支付类型: alipay, wechat, qq')
    channel_type = Column(String(20), nullable=False, comment='支付渠道: alipay, alipay_f2f, codepay, epay, wechat')
    channel_id = Column(Integer, ForeignKey('frp_payment_channels.id', ondelete='SET NULL'), comment='关联的支付渠道ID')
    is_enabled = Column(Boolean, default=False, comment='是否启用')
    # config_data = Column(JSON, comment='配置数据（已废弃，使用channel_id关联）')  # 已删除

    # 关联关系
    user = relationship("User", back_populates="payment_configs")
    payment_channel = relationship("PaymentChannel", back_populates="payment_configs")

    def __repr__(self):
        return f"<PaymentConfig(id={self.id}, user_id={self.user_id}, payment_type='{self.payment_type}', channel_id={self.channel_id})>"
