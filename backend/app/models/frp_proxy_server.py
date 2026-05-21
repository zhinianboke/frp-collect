"""
FRP代理服务器模型
"""
from sqlalchemy import Column, String, Integer, ForeignKey, DateTime, Boolean, DECIMAL
from sqlalchemy.orm import relationship
from datetime import datetime

from .base import BaseModel


class FrpProxyServer(BaseModel):
    """FRP代理服务器表"""
    __tablename__ = "frp_proxy_servers"

    name = Column(String(100), nullable=False, comment='服务器名称')
    owner_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='所有者ID')
    user_id = Column(Integer, ForeignKey('frp_users.id'), nullable=False, comment='对接者ID')
    server_id = Column(Integer, ForeignKey('frp_servers.id'), nullable=False, comment='原服务器ID')
    price = Column(DECIMAL(10, 2), comment='售价')
    is_listed = Column(Boolean, default=True, comment='是否上架: 1=上架, 0=下架')
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')
    
    # 关联关系
    owner = relationship("User", foreign_keys=[owner_id], back_populates="owned_proxy_servers")
    user = relationship("User", foreign_keys=[user_id], back_populates="proxy_servers")
    server = relationship("Server", back_populates="proxy_servers")
    
    def __repr__(self):
        return f"<FrpProxyServer(id={self.id}, name='{self.name}', owner_id={self.owner_id}, user_id={self.user_id})>"
