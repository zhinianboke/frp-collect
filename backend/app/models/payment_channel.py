"""
支付渠道数据模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import relationship
import enum
from app.models.base import BaseModel


class PaymentChannelType(enum.Enum):
    """支付渠道类型枚举"""
    ALIPAY = "alipay"           # 支付宝
    ALIPAY_F2F = "alipay_f2f"   # 支付宝当面付
    WECHAT = "wechat"           # 微信支付
    CODEPAY = "codepay"         # 码支付
    EPAY = "epay"               # 易支付


class PaymentChannel(BaseModel):
    """支付渠道配置表"""
    __tablename__ = "frp_payment_channels"

    user_id = Column(Integer, ForeignKey("frp_users.id", ondelete="CASCADE"), nullable=False, comment="用户ID（管理员）")
    channel_name = Column(String(100), nullable=False, comment="渠道名称（用户自定义）")
    channel_type = Column(String(50), nullable=False, comment="渠道类型：alipay, alipay_f2f, codepay, epay, wechat")
    supported_methods = Column(JSON, nullable=False, comment="支持的支付方式：[\"alipay\", \"wechat\", \"qq\"]")
    config_data = Column(JSON, nullable=False, comment="渠道配置数据")
    is_enabled = Column(Boolean, default=True, comment="是否启用")
    sort_order = Column(Integer, default=0, comment="排序")
    remark = Column(Text, comment="备注说明")

    # 关联关系
    user = relationship("User", back_populates="payment_channels")
    payment_configs = relationship("PaymentConfig", back_populates="payment_channel")

    # 唯一约束
    __table_args__ = (
        UniqueConstraint('user_id', 'channel_name', name='unique_user_channel_name'),
    )

    def __repr__(self):
        return f"<PaymentChannel(id={self.id}, user_id={self.user_id}, channel_name='{self.channel_name}', channel_type='{self.channel_type}')>"
