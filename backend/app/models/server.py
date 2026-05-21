"""
服务器模型
"""
from decimal import Decimal
from sqlalchemy import Column, String, Integer, Boolean, Text, ForeignKey, Enum, DateTime
from sqlalchemy.types import DECIMAL
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class ServerStatus(enum.Enum):
    """服务器状态枚举"""
    ACTIVE = "active"        # 活跃
    INACTIVE = "inactive"    # 非活跃
    MAINTENANCE = "maintenance"  # 维护中


class Server(BaseModel):
    """服务器表"""
    __tablename__ = "frp_servers"

    name = Column(String(100), nullable=False, comment='服务器名称')
    ip = Column(String(45), nullable=False, comment='IP地址')

    # FRP相关配置
    frp_port = Column(Integer, default=7000, comment='FRP服务端口')
    frp_dashboard_port = Column(Integer, default=7500, comment='FRP控制面板端口')
    frp_dashboard_user = Column(String(50), comment='FRP控制面板用户名')
    frp_dashboard_pwd = Column(String(255), comment='FRP控制面板密码')
    port_range = Column(String(255), comment='端口范围')
    domain = Column(String(255), comment='域名')

    # 带宽配置
    upload_bandwidth = Column(Integer, comment='上行带宽(Mbps)')
    download_bandwidth = Column(Integer, comment='下行带宽(Mbps)')

    # 价格配置
    cost_price = Column(DECIMAL(10, 2), default=0.00, comment='成本价格(每月)')
    proxy_price = Column(DECIMAL(10, 2), comment='对接价格(每月)')
    sale_price = Column(DECIMAL(10, 2), comment='售价(每月)')

    # 服务器信息
    location = Column(String(100), comment='服务器位置')
    description = Column(Text, comment='服务器描述')
    owner_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='所有者ID')
    is_proxy = Column(Boolean, default=False, comment='是否可对接')
    is_listed = Column(Boolean, default=True, comment='是否上架: 1=上架, 0=下架')
    status = Column(Enum(ServerStatus, values_callable=lambda x: [e.value for e in x]), default=ServerStatus.ACTIVE, comment='服务器状态')

    # 监控相关
    last_check_at = Column(String(50), comment='最后检查时间')
    response_time = Column(Integer, comment='响应时间(ms)')
    uptime = Column(DECIMAL(5, 2), default=100.00, comment='在线率(%)')

    # 服务器到期日
    expire_date = Column(DateTime, comment='服务器到期日')

    # 关联关系
    owner = relationship("User", back_populates="servers")
    orders = relationship("Order", back_populates="server", cascade="all, delete-orphan")
    frp_configs = relationship("FrpConfig", back_populates="server", cascade="all, delete-orphan")
    local_configs = relationship("FrpLocalConfig", back_populates="server", cascade="all, delete-orphan")
    # monitor_records = relationship("ServerMonitor", back_populates="server", cascade="all, delete-orphan")  # 已删除
    proxy_servers = relationship("FrpProxyServer", back_populates="server", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Server(id={self.id}, name='{self.name}', ip='{self.ip}')>"
    
    def is_online(self):
        """检查服务器是否在线"""
        return self.status == ServerStatus.ACTIVE
    
    def get_display_price(self):
        """获取显示价格（总是返回Decimal类型）"""
        return self.sale_price or self.cost_price or Decimal('0.00')
