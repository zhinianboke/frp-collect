"""
系统相关模型
"""
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum, DateTime, JSON
from sqlalchemy.types import DECIMAL
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class BalanceLogType(enum.Enum):
    """余额变更类型枚举"""
    RECHARGE = "recharge"    # 充值
    CONSUME = "consume"      # 消费
    REFUND = "refund"        # 退款
    REWARD = "reward"        # 奖励
    DEDUCT = "deduct"        # 扣除


# PaymentChannel相关枚举已删除


# class EmailTemplateStatus(enum.Enum):  # 已删除
#     """邮件模板状态枚举"""
#     ACTIVE = "active"       # 启用
#     INACTIVE = "inactive"   # 禁用


# class ServerMonitorStatus(enum.Enum):  # 已删除
#     """服务器监控状态枚举"""
#     ONLINE = "online"       # 在线
#     OFFLINE = "offline"     # 离线
#     ERROR = "error"         # 错误


class BalanceLog(BaseModel):
    """余额变更记录表"""
    __tablename__ = "frp_balance_logs"
    
    user_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='用户ID')
    type = Column(Enum(BalanceLogType, values_callable=lambda x: [e.value for e in x]), nullable=False, comment='变更类型')
    amount = Column(DECIMAL(10, 2), nullable=False, comment='变更金额')
    balance_before = Column(DECIMAL(10, 2), nullable=False, comment='变更前余额')
    balance_after = Column(DECIMAL(10, 2), nullable=False, comment='变更后余额')
    order_id = Column(Integer, ForeignKey('frp_orders.id'), comment='关联订单ID')
    description = Column(Text, comment='变更描述')
    
    # 关联关系
    user = relationship("User", back_populates="balance_logs")
    order = relationship("Order", back_populates="balance_logs")
    
    def __repr__(self):
        return f"<BalanceLog(id={self.id}, user_id={self.user_id}, type='{self.type}', amount={self.amount})>"


# class AuditLog(BaseModel):  # 已删除
#     """审计日志表"""
#     __tablename__ = "frp_audit_logs"
#
#     user_id = Column(Integer, ForeignKey('frp_users.id'), comment='用户ID')
#     action = Column(String(100), nullable=False, comment='操作动作')
#     resource_type = Column(String(50), comment='资源类型')
#     resource_id = Column(Integer, comment='资源ID')
#     ip_address = Column(String(45), comment='IP地址')
#     user_agent = Column(Text, comment='用户代理')
#     details = Column(JSON, comment='详细信息')
#
#     # 关联关系
#     user = relationship("User", back_populates="audit_logs")
#
#     def __repr__(self):
#         return f"<AuditLog(id={self.id}, action='{self.action}', user_id={self.user_id})>"


class SystemConfig(BaseModel):
    """系统配置表"""
    __tablename__ = "frp_system_configs"
    
    key_name = Column(String(100), unique=True, nullable=False, comment='配置键名')
    value = Column(Text, comment='配置值')
    description = Column(Text, comment='配置描述')
    type = Column(String(20), default='string', comment='配置类型')
    
    def __repr__(self):
        return f"<SystemConfig(id={self.id}, key='{self.key_name}', value='{self.value}')>"


# PaymentChannel模型已删除


# class EmailTemplate(BaseModel):  # 已删除
#     """邮件模板表"""
#     __tablename__ = "frp_email_templates"
#
#     name = Column(String(100), unique=True, nullable=False, comment='模板名称')
#     subject = Column(String(255), nullable=False, comment='邮件主题')
#     content = Column(Text, nullable=False, comment='邮件内容')
#     variables = Column(JSON, comment='模板变量')
#     status = Column(Enum('active', 'inactive', name='email_template_status'), default='active', comment='模板状态')
#
#     def __repr__(self):
#         return f"<EmailTemplate(id={self.id}, name='{self.name}')>"


# class ServerMonitor(BaseModel):  # 已删除
#     """服务器监控记录表"""
#     __tablename__ = "frp_server_monitors"
#
#     server_id = Column(Integer, ForeignKey('frp_servers.id'), nullable=False, comment='服务器ID')
#     status = Column(Enum('online', 'offline', 'timeout', name='server_monitor_status'), nullable=False, comment='监控状态')
#     response_time = Column(Integer, comment='响应时间(ms)')
#     error_message = Column(Text, comment='错误信息')
#     checked_at = Column(DateTime, nullable=False, comment='检查时间')
#
#     # 关联关系
#     server = relationship("Server", back_populates="monitor_records")
#
#     def __repr__(self):
#         return f"<ServerMonitor(id={self.id}, server_id={self.server_id}, status='{self.status}')>"
