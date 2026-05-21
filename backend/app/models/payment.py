"""
支付相关模型
"""
from sqlalchemy import Column, String, Integer, DECIMAL, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import enum

from .base import BaseModel


class PaymentStatus(enum.Enum):
    """支付状态枚举"""
    SUCCESS = "success"     # 支付成功
    FAILED = "failed"       # 支付失败
    REFUNDED = "refunded"   # 已退款


class Payment(BaseModel):
    """支付记录表"""
    __tablename__ = "frp_payments"

    # 基本信息
    payment_no = Column(String(32), nullable=False, unique=True, index=True, comment='支付流水号')
    order_id = Column(Integer, ForeignKey('frp_orders.id'), nullable=False, comment='订单ID')
    order_no = Column(String(32), nullable=False, comment='订单编号')
    user_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='用户ID')

    # 支付金额信息
    amount = Column(DECIMAL(10, 2), nullable=False, comment='支付金额')
    currency = Column(String(10), default='CNY', comment='货币类型')

    # 支付方式信息
    payment_method = Column(String(20), nullable=False, comment='支付方式')
    payment_channel = Column(String(50), nullable=False, comment='支付渠道')

    # 第三方支付信息
    third_party_trade_no = Column(String(64), nullable=False, comment='第三方交易号')
    third_party_out_trade_no = Column(String(64), nullable=False, comment='第三方商户订单号')

    # 支付宝特有字段
    alipay_trade_status = Column(String(20), comment='支付宝交易状态')
    alipay_buyer_id = Column(String(32), comment='支付宝买家ID')
    alipay_buyer_email = Column(String(100), comment='支付宝买家邮箱')
    alipay_seller_id = Column(String(32), comment='支付宝卖家ID')
    alipay_seller_email = Column(String(100), comment='支付宝卖家邮箱')
    alipay_total_amount = Column(DECIMAL(10, 2), comment='支付宝交易金额')
    alipay_receipt_amount = Column(DECIMAL(10, 2), comment='支付宝实收金额')
    alipay_invoice_amount = Column(DECIMAL(10, 2), comment='支付宝开票金额')
    alipay_point_amount = Column(DECIMAL(10, 2), comment='支付宝集分宝金额')

    # 支付状态
    status = Column(String(20), nullable=False, default=PaymentStatus.SUCCESS.value, comment='支付状态')

    # 时间字段
    paid_at = Column(DateTime, nullable=False, comment='支付时间')
    notify_time = Column(DateTime, comment='通知时间')

    # 通知相关
    notify_id = Column(String(128), comment='通知ID')
    notify_data = Column(Text, comment='原始通知数据')
    verify_result = Column(Integer, default=1, comment='验签结果(1:成功,0:失败)')

    # 其他信息
    client_ip = Column(String(45), comment='客户端IP')
    remark = Column(Text, comment='备注')

    # 关系
    order = relationship("Order")
    user = relationship("User")

    def __repr__(self):
        return f"<Payment(id={self.id}, payment_no='{self.payment_no}', amount={self.amount})>"

    @property
    def is_success(self):
        """是否支付成功"""
        return self.status == PaymentStatus.SUCCESS.value


# 添加索引
Index('idx_payments_order_user', Payment.order_id, Payment.user_id)
Index('idx_payments_third_party', Payment.third_party_trade_no)
