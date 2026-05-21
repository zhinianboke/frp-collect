"""
用户模型
"""
from sqlalchemy import Column, String, Enum, Integer, ForeignKey
from sqlalchemy.types import DECIMAL
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class UserRole(enum.Enum):
    """用户角色枚举"""
    SUPER_ADMIN = "SUPER_ADMIN"  # 超级管理员
    ADMIN = "ADMIN"              # 管理员
    USER = "USER"                # 普通用户


class UserStatus(enum.Enum):
    """用户状态枚举"""
    ACTIVE = "active"      # 活跃
    INACTIVE = "inactive"  # 非活跃
    BANNED = "banned"      # 被禁用



class User(BaseModel):
    """用户表"""
    __tablename__ = "frp_users"
    
    username = Column(String(50), unique=True, nullable=False, index=True, comment='用户名')
    email = Column(String(100), unique=True, nullable=False, index=True, comment='邮箱')
    password = Column(String(255), nullable=False, comment='密码哈希')
    role = Column(Enum(UserRole, values_callable=lambda x: [e.value for e in x]), default=UserRole.USER, nullable=False, comment='用户角色')
    balance = Column(DECIMAL(10, 2), default=0.00, comment='账户余额')
    token = Column(String(255), comment='用户Token')
    # avatar = Column(String(255), comment='头像URL')  # 已删除
    phone = Column(String(20), comment='手机号')
    status = Column(Enum(UserStatus, values_callable=lambda x: [e.value for e in x]), default=UserStatus.ACTIVE, comment='用户状态')
    last_login_at = Column(String(50), comment='最后登录时间')
    # last_login_ip = Column(String(45), comment='最后登录IP')  # 已删除
    email_verified = Column(Integer, default=0, comment='邮箱是否验证')
    parent_admin_id = Column(Integer, ForeignKey('frp_users.id'), nullable=True, comment='所属管理员ID（仅普通用户）')
    invite_code = Column(String(16), nullable=True, unique=True, comment='邀请码（仅管理员用户）')
    
    # 关联关系
    servers = relationship("Server", back_populates="owner", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    balance_logs = relationship("BalanceLog", back_populates="user", cascade="all, delete-orphan")
    # audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")  # 已删除

    # FRP代理服务器关联关系
    owned_proxy_servers = relationship("FrpProxyServer", foreign_keys="FrpProxyServer.owner_id", back_populates="owner", cascade="all, delete-orphan")
    proxy_servers = relationship("FrpProxyServer", foreign_keys="FrpProxyServer.user_id", back_populates="user", cascade="all, delete-orphan")

    # 自关联关系：管理员和普通用户的关系
    parent_admin = relationship("User", remote_side="User.id", backref="managed_users")
    
    # 关系
    payment_configs = relationship("PaymentConfig", back_populates="user", cascade="all, delete-orphan")
    payment_channels = relationship("PaymentChannel", back_populates="user", cascade="all, delete-orphan")
    support_config = relationship("SupportConfig", back_populates="user", uselist=False, foreign_keys="SupportConfig.user_id")

    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"

    def has_role(self, roles):
        """检查用户是否有指定角色"""
        if isinstance(roles, str):
            roles = [roles]
        return self.role.value in roles

    def is_admin(self):
        """检查是否是管理员"""
        return self.role in [UserRole.SUPER_ADMIN, UserRole.ADMIN]

    def is_super_admin(self):
        """检查是否是超级管理员"""
        return self.role == UserRole.SUPER_ADMIN
