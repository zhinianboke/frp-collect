"""
售后服务配置Pydantic模式
"""
from typing import Dict, Any
from pydantic import BaseModel


class QQServiceConfig(BaseModel):
    """QQ客服配置"""
    enabled: bool = False
    qq_number: str = ""
    service_time: str = "9:00-22:00"


class WechatServiceConfig(BaseModel):
    """微信客服配置"""
    enabled: bool = False
    wechat_id: str = ""
    service_time: str = "9:00-22:00"


class ServiceTermsConfig(BaseModel):
    """服务条款配置"""
    terms_of_service: str = ""
    refund_policy: str = ""
    usage_notice: str = ""


class NoticeConfig(BaseModel):
    """公告配置"""
    enabled: bool = False
    title: str = ""
    content: str = ""
    type: str = "info"
    positions: list = []


class SupportConfigCreate(BaseModel):
    """创建售后服务配置"""
    qq_service: QQServiceConfig
    wechat_service: WechatServiceConfig
    service_terms: ServiceTermsConfig
    notice_config: NoticeConfig


class SupportConfigResponse(BaseModel):
    """售后服务配置响应"""
    qq_service: QQServiceConfig
    wechat_service: WechatServiceConfig
    service_terms: ServiceTermsConfig
    notice_config: NoticeConfig

    class Config:
        from_attributes = True

    @classmethod
    def from_db_model(cls, config):
        """从数据库模型创建响应对象"""
        return cls(
            qq_service=QQServiceConfig(**config.qq_service) if config.qq_service else QQServiceConfig(),
            wechat_service=WechatServiceConfig(**config.wechat_service) if config.wechat_service else WechatServiceConfig(),
            service_terms=ServiceTermsConfig(**config.service_terms) if config.service_terms else ServiceTermsConfig(),
            notice_config=NoticeConfig(**config.notice_config) if config.notice_config else NoticeConfig()
        )
