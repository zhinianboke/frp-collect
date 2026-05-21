"""
FRP配置模型
"""
from sqlalchemy import Column, String, Integer, Text, ForeignKey, Enum, DateTime
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class FrpConfigStatus(enum.Enum):
    """FRP配置状态枚举"""
    ACTIVE = "active"       # 激活
    INACTIVE = "inactive"   # 未激活
    EXPIRED = "expired"     # 已过期
    SUSPENDED = "suspended" # 已暂停


class FrpProtocol(enum.Enum):
    """FRP协议类型枚举"""
    TCP = "tcp"
    UDP = "udp"
    HTTP = "http"
    HTTPS = "https"
    STCP = "stcp"
    SUDP = "sudp"


class FrpConfig(BaseModel):
    """FRP配置信息表"""
    __tablename__ = "frp_config_info"

    user_id = Column(String(50), comment='用户ID')
    username = Column(String(50), comment='FRP认证用户名')
    password = Column(String(50), comment='FRP认证密码')
    server_id = Column(Integer, ForeignKey('frp_servers.id'), comment='服务器ID')
    vdate = Column(String(20), comment='生效日期')
    mdate = Column(String(20), comment='到期日期')
    # resone = Column(String(200), comment='禁用原因')  # 已删除（拼写错误）
    status = Column(Enum('active', 'inactive', 'expired', 'disabled', name='frp_config_status'),
                   default='active', comment='配置状态')
    max_tunnels = Column(Integer, default=5, comment='最大通道数量')
    
    # 关联关系
    server = relationship("Server", back_populates="frp_configs")
    ports = relationship("FrpPort", back_populates="config", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<FrpConfig(id={self.id}, user_id={self.user_id}, server_id={self.server_id})>"
    
    def is_active(self):
        """检查配置是否激活"""
        return self.status == 'active'

    def is_expired(self):
        """检查配置是否过期"""
        from datetime import datetime
        if not self.mdate:
            return False
        try:
            expire_date = datetime.strptime(self.mdate, '%Y-%m-%d')
            return expire_date < datetime.now()
        except:
            return False


class FrpPort(BaseModel):
    """FRP端口信息表"""
    __tablename__ = "frp_port_info"

    config_id = Column(Integer, ForeignKey('frp_config_info.id'), nullable=False, comment='配置ID')
    port = Column(Integer, nullable=False, comment='端口号')

    # 关联关系
    config = relationship("FrpConfig", back_populates="ports")

    def __repr__(self):
        return f"<FrpPort(id={self.id}, config_id={self.config_id}, port={self.port})>"


class FrpLocalConfig(BaseModel):
    """FRP内网通道配置表"""
    __tablename__ = "frp_local_configs"

    server_id = Column(Integer, ForeignKey('frp_servers.id'), nullable=False, comment='服务器ID')
    package_code = Column(String(50), comment='套餐代码，关联套餐ID')
    name = Column(String(100), nullable=False, comment='通道名称')
    local_ip = Column(String(45), nullable=False, default='127.0.0.1', comment='本地IP')
    local_port = Column(Integer, nullable=False, comment='本地端口')
    remote_port = Column(Integer, comment='远程端口')
    protocol = Column(Enum('tcp', 'udp', 'http', 'https', 'stcp', 'sudp', name='frp_protocol'),
                     nullable=False, comment='协议类型')
    custom_domain = Column(String(255), comment='自定义域名')

    # 关联关系
    server = relationship("Server", back_populates="local_configs")

    def __repr__(self):
        return f"<FrpLocalConfig(id={self.id}, name='{self.name}', protocol='{self.protocol}')>"
