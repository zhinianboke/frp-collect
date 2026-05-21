"""
售后服务配置模型
"""
from sqlalchemy import Column, Integer, JSON, ForeignKey
from sqlalchemy.orm import relationship

from app.models.base import Base


class SupportConfig(Base):
    """售后服务配置表"""
    __tablename__ = "frp_support_configs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("frp_users.id"), nullable=False, index=True)
    
    # QQ客服配置
    qq_service = Column(JSON, default={
        "enabled": False,
        "qq_number": "",
        "service_time": "9:00-22:00"
    })
    
    # 微信客服配置
    wechat_service = Column(JSON, default={
        "enabled": False,
        "wechat_id": "",
        "service_time": "9:00-22:00"
    })

    # 服务条款配置
    service_terms = Column(JSON)

    # 公告配置
    notice_config = Column(JSON)

    # 关联用户
    user = relationship("User", back_populates="support_config")
