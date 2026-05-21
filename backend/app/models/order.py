"""
订单模型
"""
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum, DateTime
from sqlalchemy.types import DECIMAL
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class OrderStatus(enum.Enum):
    """订单状态枚举"""
    PENDING = "pending"        # 待支付
    PROCESSING = "processing"  # 处理中（用于防止并发）
    PAID = "paid"             # 已支付
    ACTIVE = "active"         # 已开通
    EXPIRED = "expired"       # 已到期
    CANCELLED = "cancelled"   # 已取消
    REFUNDED = "refunded"     # 已退款


class PaymentMethod(enum.Enum):
    """支付方式枚举"""
    BALANCE = "balance"     # 余额支付
    ALIPAY = "alipay"      # 支付宝
    WECHAT = "wechat"      # 微信支付
    QQ = "qq"              # QQ钱包
    BANK = "bank"          # 银行卡


class Order(BaseModel):
    """订单表"""
    __tablename__ = "frp_orders"
    
    order_no = Column(String(32), unique=True, nullable=False, index=True, comment='订单号')
    user_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='用户ID')
    server_id = Column(Integer, ForeignKey('frp_servers.id'), nullable=True, comment='服务器ID')

    # 套餐相关（支持续费）
    package_id = Column(Integer, ForeignKey('frp_config_info.id'), nullable=True, comment='套餐ID')
    package_name = Column(String(100), comment='套餐名称')
    server_name = Column(String(100), comment='服务器名称')

    # 金额相关
    amount = Column(DECIMAL(10, 2), nullable=False, comment='订单金额')
    original_price = Column(DECIMAL(10, 2), comment='原价')
    final_amount = Column(DECIMAL(10, 2), comment='实付金额')
    discount_amount = Column(DECIMAL(10, 2), default=0.00, comment='优惠金额')
    # coupon_code = Column(String(50), comment='优惠券代码')  # 已删除

    # 时长相关
    duration = Column(Integer, nullable=False, comment='购买时长(天)')
    current_expire_date = Column(DateTime, comment='当前到期时间')
    new_expire_date = Column(DateTime, comment='新到期时间')

    # 订单状态
    status = Column(Enum(OrderStatus, values_callable=lambda x: [e.value for e in x]), default=OrderStatus.PENDING, comment='订单状态')

    # 支付相关
    payment_method = Column(String(50), comment='支付方式')
    payment_channel = Column(String(50), comment='支付渠道')
    payment_id = Column(String(100), comment='第三方支付ID')
    paid_at = Column(DateTime, comment='支付时间')
    expire_at = Column(DateTime, comment='订单过期时间')

    # 支付宝相关字段
    alipay_trade_no = Column(String(64), comment='支付宝交易号')
    alipay_out_trade_no = Column(String(64), comment='商户订单号')

    # 退款相关
    refund_amount = Column(DECIMAL(10, 2), default=0.00, comment='退款金额')
    refund_reason = Column(Text, comment='退款原因')

    # 其他信息
    user_ip = Column(String(45), comment='用户IP')
    user_agent = Column(Text, comment='用户代理')
    notes = Column(Text, comment='订单备注')
    
    # 关联关系
    user = relationship("User", back_populates="orders")
    server = relationship("Server", back_populates="orders")
    package = relationship("FrpConfig", foreign_keys=[package_id])
    balance_logs = relationship("BalanceLog", back_populates="order")
    payments = relationship("Payment", back_populates="order", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Order(id={self.id}, order_no='{self.order_no}', status='{self.status}')>"

    @property
    def is_paid(self):
        """是否已支付"""
        return self.status in [OrderStatus.PAID, OrderStatus.ACTIVE]

    @property
    def is_expired(self):
        """是否已过期"""
        from datetime import datetime
        if self.expire_at and datetime.now() > self.expire_at:
            return True
        return self.status == OrderStatus.EXPIRED
    
    def is_active(self):
        """检查订单是否有效"""
        return self.status == OrderStatus.ACTIVE
    
    def can_refund(self):
        """检查是否可以退款"""
        return self.status in [OrderStatus.PAID, OrderStatus.ACTIVE] and self.refund_amount == 0
