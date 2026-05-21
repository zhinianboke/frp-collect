"""
邮箱配置模型
"""
from sqlalchemy import Column, Integer, String, Boolean, Text
from app.models.base import Base


class EmailConfig(Base):
    """系统邮箱配置表（超级管理员专用）"""
    __tablename__ = "frp_email_configs"

    id = Column(Integer, primary_key=True, index=True)

    # SMTP服务器配置
    smtp_host = Column(String(255), nullable=False, comment='SMTP服务器地址')
    smtp_port = Column(Integer, default=587, comment='SMTP端口')
    smtp_use_tls = Column(Boolean, default=True, comment='是否使用TLS')
    smtp_use_ssl = Column(Boolean, default=False, comment='是否使用SSL')

    # 认证信息
    smtp_user = Column(String(255), nullable=False, comment='SMTP用户名')
    smtp_password = Column(String(255), nullable=False, comment='SMTP密码')

    # 发件人信息
    from_email = Column(String(255), comment='发件人邮箱')
    from_name = Column(String(100), default="FRP代理服务", comment='发件人名称')

    # 配置状态
    is_active = Column(Boolean, default=True, comment='是否启用')
    is_default = Column(Boolean, default=False, comment='是否为默认配置')

    # 配置描述
    config_name = Column(String(100), comment='配置名称')
    description = Column(Text, comment='配置描述')

    # 测试状态
    last_test_at = Column(String(50), comment='最后测试时间')
    test_status = Column(String(20), comment='测试状态: success, failed, pending')
    test_message = Column(Text, comment='测试结果消息')

    def __repr__(self):
        return f"<EmailConfig(id={self.id}, name='{self.config_name}', host='{self.smtp_host}')>"
